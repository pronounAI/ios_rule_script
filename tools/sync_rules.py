#!/usr/bin/env python3
"""Maintain rule/{Egern,QuantumultX,Surge,Loon} from upstream open rule sources.

Category layout and per-category source lists come from the original
blackmatrix7/ios_rule_script READMEs kept in this fork: each
rule/Surge/<Category>/README.md lists its upstream data sources plus
included sub-rules and excluded rules. This script fetches those sources,
merges/dedupes them into a canonical rule set per category, and renders
the four maintained clients in the original directory layout.

Safety rules:
- QuantumultX rendering drops IP-prefix domain keywords (for example
  117.41.224.), which can never match there because pure-IP requests
  skip host rules; Surge keeps them, where they match IP hostnames.
- A category whose sources partly fail keeps its previous data merged in,
  so a dead upstream never silently deletes rules.
- A category that would shrink below half of its previous size keeps the
  previous data and is reported for manual review.
- Files are only rewritten when their rule body actually changes, so
  scheduled runs commit only real changes.
"""

import argparse
import collections
import concurrent.futures
import datetime
import ipaddress
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIENTS = ["Egern", "QuantumultX", "Surge", "Loon"]
REPO_URL = "https://github.com/pronounAI/ios_rule_script"
RAW_BASE = "https://raw.githubusercontent.com/pronounAI/ios_rule_script/master"

TYPE_ALIASES = {
    "HOST": "DOMAIN",
    "HOST-SUFFIX": "DOMAIN-SUFFIX",
    "HOST-KEYWORD": "DOMAIN-KEYWORD",
    "HOST-WILDCARD": "DOMAIN-WILDCARD",
    "IP6-CIDR": "IP-CIDR6",
    "IP-CIDR6": "IP-CIDR6",
    "DOMAIN": "DOMAIN",
    "DOMAIN-SUFFIX": "DOMAIN-SUFFIX",
    "DOMAIN-KEYWORD": "DOMAIN-KEYWORD",
    "DOMAIN-WILDCARD": "DOMAIN-WILDCARD",
    "DOMAIN-REGEX": "DOMAIN-REGEX",
    "IP-CIDR": "IP-CIDR",
    "IP-ASN": "IP-ASN",
    "GEOIP": "GEOIP",
    "PROCESS-NAME": "PROCESS-NAME",
    "USER-AGENT": "USER-AGENT",
    "URL-REGEX": "URL-REGEX",
    "DEST-PORT": "DEST-PORT",
}
DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)([a-z0-9_](?:[a-z0-9_-]*[a-z0-9_])?\.)*[a-z0-9_](?:[a-z0-9_-]*[a-z0-9_])?$"
)


def valid_domain(value):
    return bool(DOMAIN_RE.match(value)) and "." in value or value in ("localhost",)


def normalize(rule_type, value):
    """Return canonical (type, value) or None if invalid/unsupported."""
    rule_type = TYPE_ALIASES.get(rule_type.strip().upper())
    if not rule_type:
        return None
    value = value.strip().strip("'\"")
    if not value:
        return None
    if rule_type in ("DOMAIN", "DOMAIN-SUFFIX"):
        value = value.lower().lstrip(".").rstrip(".")
        if value.startswith("*."):
            value = value[2:]
            rule_type = "DOMAIN-SUFFIX"
        if not valid_domain(value):
            return None
    elif rule_type == "DOMAIN-KEYWORD":
        value = value.lower()
        if any(c in value for c in ", \t"):
            return None
    elif rule_type in ("IP-CIDR", "IP-CIDR6"):
        try:
            net = ipaddress.ip_network(value, strict=False)
        except ValueError:
            return None
        if rule_type == "IP-CIDR" and net.version != 4:
            rule_type = "IP-CIDR6"
        if rule_type == "IP-CIDR6" and net.version != 6:
            rule_type = "IP-CIDR"
        value = str(net)
    elif rule_type == "IP-ASN":
        value = value.upper().removeprefix("AS")
        if not value.isdigit():
            return None
    elif rule_type == "GEOIP":
        value = value.upper()
        if not re.fullmatch(r"[A-Z]{2}", value):
            return None
    elif rule_type in ("PROCESS-NAME", "USER-AGENT", "DOMAIN-WILDCARD"):
        if "," in value:
            return None
    elif rule_type in ("URL-REGEX", "DOMAIN-REGEX"):
        if "," in value:
            return None
    return (rule_type, value)


def parse_line(line, url=""):
    """Parse one source line into a canonical rule, or None."""
    line = line.strip().lstrip("\ufeff")
    if not line:
        return None
    if line.startswith(("#", "//", ";", "!", "[")):
        return None
    if line in ("payload:", "rules:"):
        return None
    # YAML list item
    if line.startswith("- "):
        line = line[2:].strip()
        if line.startswith("#"):
            return None
    line = line.strip("'\"")
    if not line or line.startswith("#"):
        return None
    # AdBlock style
    if line.startswith("@@"):
        return None  # exception rule: not a positive match
    if line.startswith("||"):
        host = re.split(r"[\^/$*]", line[2:], maxsplit=1)[0]
        return normalize("DOMAIN-SUFFIX", host)
    if line.startswith("|"):
        m = re.match(r"\|https?://([^/:]+)", line)
        return normalize("DOMAIN", m.group(1)) if m else None
    if "##" in line or "#@#" in line or "#?#" in line:
        return None  # cosmetic filter
    # v2fly domain-list-community style
    m = re.match(r"(domain|full|keyword|regexp):(.+)", line)
    if m:
        kind, value = m.group(1), m.group(2).split("@")[0].strip()
        return normalize(
            {"domain": "DOMAIN-SUFFIX", "full": "DOMAIN",
             "keyword": "DOMAIN-KEYWORD", "regexp": "DOMAIN-REGEX"}[kind],
            value,
        )
    if line.startswith("include:"):
        return None
    # Typed rule: TYPE,value[,extra...]
    if "," in line:
        parts = line.split(",")
        head = parts[0].strip().upper()
        if head in TYPE_ALIASES and len(parts) >= 2:
            if head not in ("URL-REGEX", "DOMAIN-REGEX"):
                parts[1] = parts[1].split(" //")[0].strip()
            # USER-AGENT / URL-REGEX values may contain commas in the
            # middle; the last field is policy/no-resolve in QX/Surge.
            if head in ("USER-AGENT", "URL-REGEX") and len(parts) > 2:
                value = ",".join(parts[1:-1]) if parts[-1].strip() not in (
                    "no-resolve",) else ",".join(parts[1:-1])
                # If value itself had no comma this still works when the
                # trailing field is a policy name; fall back below.
                cand = normalize(head, value)
                if cand:
                    return cand
            return normalize(head, parts[1])
        return None
    # URL line (tracker lists etc.)
    m = re.match(r"https?://([^/:]+)", line)
    if m:
        host = m.group(1)
        try:
            ip = ipaddress.ip_address(host)
            return normalize("IP-CIDR" if ip.version == 4 else "IP-CIDR6",
                             f"{host}/{32 if ip.version == 4 else 128}")
        except ValueError:
            return normalize("DOMAIN", host)
    # Plain CIDR / IP
    try:
        net = ipaddress.ip_network(line, strict=False)
        return normalize("IP-CIDR" if net.version == 4 else "IP-CIDR6", str(net))
    except ValueError:
        pass
    # Plain ASN (only in ASN lists)
    if re.fullmatch(r"(AS)?\d+", line, re.I) and "asn" in url.lower():
        return normalize("IP-ASN", line)
    # Domain-set style: .example.com = suffix, example.com = exact in
    # domain-set files; plain domain lists elsewhere mean suffix.
    if line.startswith("+."):
        return normalize("DOMAIN-SUFFIX", line[2:])
    if line.startswith("."):
        return normalize("DOMAIN-SUFFIX", line[1:])
    if line.startswith("*."):
        return normalize("DOMAIN-SUFFIX", line[2:])
    if valid_domain(line.lower()):
        return normalize("DOMAIN-SUFFIX", line)
    return None


def parse_text(text, url=""):
    rules = set()
    for line in text.splitlines():
        rule = parse_line(line, url)
        if rule:
            rules.add(rule)
    return rules


def parse_domainset(text):
    """Original _Domain.list files: .x = suffix, x = exact domain."""
    rules = set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("."):
            rule = normalize("DOMAIN-SUFFIX", line[1:])
        else:
            rule = normalize("DOMAIN", line)
        if rule:
            rules.add(rule)
    return rules


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


# Parents with no rules of their own aggregate their nested subcategories.
AGGREGATE_PARENTS = {"Cloud", "Assassin'sCreed"}
# Categories that take the @@ exception rules from an AdGuard filter
# instead of the blocking rules (whitelist placed before the parent).
EXCEPTION_CATS = {"AdGuardSDNSFilter/Direct"}
# Per-category self-description kept in the generated README preface.
CATEGORY_NOTES = {
    "MetaAI": "本分类为 metaai+museai 合并规则：Meta AI 与 Muse 两个服务的域名，"
              "经 DNS 域名服务器、解析地址与公开规则表多方核对，"
              "不含 facebook.com、meta.com 整域后缀，避免社交服务连坐。",
}


def cat_name(cat_id):
    return cat_id.rsplit("/", 1)[-1]


def category_names():
    """Top-level categories plus nested subcategories (Parent/Sub)."""
    base = os.path.join(ROOT, "rule", "Surge")
    ids = []
    for entry in sorted(os.listdir(base)):
        path = os.path.join(base, entry)
        if not os.path.isdir(path):
            continue
        ids.append(entry)
        for sub in sorted(os.listdir(path)):
            sub_path = os.path.join(path, sub)
            if os.path.isdir(sub_path) and (
                os.path.isfile(os.path.join(sub_path, f"{sub}.list"))
                or os.path.isfile(os.path.join(sub_path, "README.md"))
            ):
                ids.append(f"{entry}/{sub}")
    return ids


def parse_adguard_exceptions(text):
    rules = set()
    for line in text.splitlines():
        line = line.strip()
        m = re.match(r"^@@\|\|(\*\.)?([A-Za-z0-9.-]+)\^", line)
        if not m:
            continue
        domain = m.group(2).lower().strip(".")
        if not valid_domain(domain):
            continue
        rules.add(("DOMAIN-SUFFIX" if m.group(1) else "DOMAIN", domain))
    return rules


def parse_readme(cat):
    """Return (source_urls, included_subs, excluded_subs, chinese_name)."""
    text = ""
    for client in ("Surge", "Loon", "QuantumultX"):
        path = os.path.join(ROOT, "rule", client, cat, "README.md")
        if os.path.isfile(path):
            text = read_text(path)
            break
    sources, included, excluded, chinese = [], [], [], ""
    if not text:
        return sources, included, excluded, chinese
    m = re.search(r"^#\s*\S*\s*(.+)$", text, re.M)
    if m:
        chinese = m.group(1).strip()
    m = re.search(r"## 数据来源(.*?)(?:\n## |\Z)", text, re.S)
    if m:
        sources = re.findall(r"https?://[^\s)>\]]+", m.group(1))
    m = re.search(r"## 子规则/排除规则(.*?)(?:\n## |\Z)", text, re.S)
    if m:
        section = m.group(1)
        inc = re.search(r"已包含以下子规则.*?\n(.*?)(?:\n\s*\n|\Z)", section, re.S)
        exc = re.search(r"已排除以下规则.*?\n(.*?)(?:\n\s*\n|\Z)", section, re.S)
        for match, target in ((inc, included), (exc, excluded)):
            if not match:
                continue
            for line in match.group(1).splitlines():
                if line.startswith("|") and "---" not in line:
                    for cell in line.strip().strip("|").split("|"):
                        cell = cell.strip()
                        if cell and cell not in ("子规则", "排除规则"):
                            target.append(cell)
    return sources, included, excluded, chinese


def legacy_rules(cat):
    """Canonical rules from the files currently in the repo."""
    name = cat_name(cat)
    rules = set()
    surge = os.path.join(ROOT, "rule", "Surge", cat)
    all_file = os.path.join(surge, f"{name}_All.list")
    main_file = os.path.join(surge, f"{name}.list")
    domain_file = os.path.join(surge, f"{name}_Domain.list")
    if os.path.isfile(all_file):
        rules |= parse_text(read_text(all_file))
    elif os.path.isfile(main_file):
        rules |= parse_text(read_text(main_file))
        if os.path.isfile(domain_file):
            rules |= parse_domainset(read_text(domain_file))
    # QuantumultX keeps HOST-WILDCARD, Loon keeps GEOIP: merge both.
    for client in ("QuantumultX", "Loon"):
        path = os.path.join(ROOT, "rule", client, cat, f"{name}.list")
        if os.path.isfile(path):
            rules |= parse_text(read_text(path))
        dpath = os.path.join(ROOT, "rule", client, cat, f"{name}_Domain.list")
        if os.path.isfile(dpath):
            rules |= parse_domainset(read_text(dpath))
    return rules


def fetch_url(url):
    """Fetch one source; internal repo paths read from this repo."""
    m = re.match(
        r"https://raw\.githubusercontent\.com/(?:blackmatrix7|pronounAI)/ios_rule_script/master/(.+)",
        url,
    )
    if m:
        path = os.path.join(ROOT, m.group(1))
        if os.path.isfile(path):
            return read_text(path)
        raise FileNotFoundError(f"internal source missing: {m.group(1)}")
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/blob/(.+)", url)
    if m:
        url = f"https://raw.githubusercontent.com/{m.group(1)}/{m.group(2)}"
    last_error = None
    for _ in range(3):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (compatible; pronounAI-ios-rule-sync/1.0)",
                    "Accept": "text/plain,*/*",
                },
            )
            with urllib.request.urlopen(req, timeout=45) as resp:
                return resp.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001 - reported, not raised
            last_error = e
    raise last_error


def prune(rules):
    """Drop rules already covered by a broader rule in the same set."""
    suffixes = {v for t, v in rules if t == "DOMAIN-SUFFIX"}

    def covered_by_suffix(domain, include_self):
        labels = domain.split(".")
        start = 0 if include_self else 1
        for i in range(start, len(labels) - 1):
            if ".".join(labels[i:]) in suffixes:
                return True
        return False

    kept = set()
    for rule_type, value in rules:
        if rule_type == "DOMAIN" and covered_by_suffix(value, True):
            continue
        if rule_type == "DOMAIN-SUFFIX" and covered_by_suffix(value, False):
            continue
        kept.add((rule_type, value))
    # Collapse IP networks.
    for rule_type in ("IP-CIDR", "IP-CIDR6"):
        nets = []
        for t, v in list(kept):
            if t == rule_type:
                nets.append(ipaddress.ip_network(v))
                kept.discard((t, v))
        for net in ipaddress.collapse_addresses(nets):
            kept.add((rule_type, str(net)))
    return kept


def subtract(rules, excluded):
    suffixes = {v for t, v in excluded if t == "DOMAIN-SUFFIX"}
    kept = set()
    for rule_type, value in rules:
        if (rule_type, value) in excluded:
            continue
        if rule_type in ("DOMAIN", "DOMAIN-SUFFIX"):
            labels = value.split(".")
            if any(".".join(labels[i:]) in suffixes
                   for i in range(len(labels) - 1)):
                continue
        kept.add((rule_type, value))
    return kept


# ---------------------------------------------------------------- renderers

TYPE_ORDER = [
    "DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD",
    "DOMAIN-REGEX", "IP-CIDR", "IP-CIDR6", "IP-ASN", "GEOIP",
    "PROCESS-NAME", "USER-AGENT", "URL-REGEX", "DEST-PORT",
]


def sorted_rules(rules):
    return sorted(rules, key=lambda r: (TYPE_ORDER.index(r[0])
                                        if r[0] in TYPE_ORDER else 99, r[1]))


def counts(rules):
    counter = collections.Counter(t for t, _ in rules)
    return [(t, counter[t]) for t in TYPE_ORDER if counter[t]]


def header(cat, rules, now, type_map=None):
    lines = [
        f"# NAME: {cat}",
        "# AUTHOR: pronounAI (fork of blackmatrix7/ios_rule_script)",
        f"# REPO: {REPO_URL}",
        f"# UPDATED: {now}",
    ]
    for rule_type, count in counts(rules):
        name = type_map.get(rule_type, rule_type) if type_map else rule_type
        lines.append(f"# {name}: {count}")
    lines.append(f"# TOTAL: {len(rules)}")
    return lines


def render_typed(cat, rules, now, no_resolve, drop_types=()):
    shown = {(t, v) for t, v in rules if t not in drop_types}
    body = []
    for rule_type, value in sorted_rules(rules):
        if rule_type in drop_types:
            continue
        line = f"{rule_type},{value}"
        if no_resolve and rule_type in ("IP-CIDR", "IP-CIDR6", "IP-ASN"):
            line += ",no-resolve"
        body.append(line)
    return header(cat, shown, now) + body


def render_domainset(cat, rules, now):
    body = []
    for rule_type, value in sorted_rules(rules):
        if rule_type == "DOMAIN":
            body.append(value)
        elif rule_type == "DOMAIN-SUFFIX":
            body.append(f".{value}")
    body.sort()
    return header(cat, rules, now) + body


QX_MAP = {
    "DOMAIN": "HOST",
    "DOMAIN-SUFFIX": "HOST-SUFFIX",
    "DOMAIN-KEYWORD": "HOST-KEYWORD",
    "DOMAIN-WILDCARD": "HOST-WILDCARD",
    "IP-CIDR6": "IP6-CIDR",
}
QX_DROP = ("PROCESS-NAME", "GEOIP", "DOMAIN-REGEX", "DEST-PORT")


def is_ip_prefix_keyword(rule_type, value):
    """True for DOMAIN-KEYWORD values that are IPv4 prefixes like 117.41.224.

    Surge matches those against IP-literal hostnames, but QuantumultX
    skips host rules for pure-IP requests, so they can never match there.
    """
    if rule_type != "DOMAIN-KEYWORD":
        return False
    parts = value.rstrip(".").split(".")
    return (2 <= len(parts) <= 4
            and all(p.isdigit() and int(p) <= 255 for p in parts))


def render_qx(cat, rules, now):
    rules = {(t, v) for t, v in rules if not is_ip_prefix_keyword(t, v)}
    body = []
    for rule_type, value in sorted_rules(rules):
        if rule_type in QX_DROP:
            continue
        body.append(f"{QX_MAP.get(rule_type, rule_type)},{value},{cat}")
    shown = {(QX_MAP.get(t, t), v) for t, v in rules if t not in QX_DROP}
    lines = [
        f"# NAME: {cat}",
        "# AUTHOR: pronounAI (fork of blackmatrix7/ios_rule_script)",
        f"# REPO: {REPO_URL}",
        f"# UPDATED: {now}",
    ]
    counter = collections.Counter(t for t, _ in shown)
    for rule_type in TYPE_ORDER:
        name = QX_MAP.get(rule_type, rule_type)
        if counter[name]:
            lines.append(f"# {name}: {counter[name]}")
    lines.append(f"# TOTAL: {len(shown)}")
    return lines + body


EGERN_KEYS = [
    ("DOMAIN", "domain_set"),
    ("DOMAIN-SUFFIX", "domain_suffix_set"),
    ("DOMAIN-KEYWORD", "domain_keyword_set"),
    ("DOMAIN-WILDCARD", "domain_wildcard_set"),
    ("DOMAIN-REGEX", "domain_regex_set"),
    ("IP-CIDR", "ip_cidr_set"),
    ("IP-CIDR6", "ip_cidr6_set"),
    ("IP-ASN", "asn_set"),
    ("USER-AGENT", "user_agent_set"),
    ("URL-REGEX", "url_regex_set"),
]


def render_egern(cat, rules, now):
    shown = {(t, v) for t, v in rules
             if t in dict(EGERN_KEYS)}
    lines = [
        f"# NAME: {cat}",
        "# AUTHOR: pronounAI (fork of blackmatrix7/ios_rule_script)",
        f"# REPO: {REPO_URL}",
        f"# UPDATED: {now}",
    ]
    for rule_type, count in counts(shown):
        lines.append(f"# {rule_type}: {count}")
    lines.append(f"# TOTAL: {len(shown)}")
    if any(t in ("IP-CIDR", "IP-CIDR6", "IP-ASN") for t, _ in rules):
        lines.append("no_resolve: true")
    for rule_type, key in EGERN_KEYS:
        values = sorted(v for t, v in rules if t == rule_type)
        if not values:
            continue
        lines.append(f"{key}:")
        for value in values:
            # Quote values YAML would misread (leading *, #, etc.)
            if re.match(r"^[*#!&?|>%@`'\"\[\]{},]", value) or ": " in value:
                value = "'" + value.replace("'", "''") + "'"
            lines.append(f"  - {value}")
    return lines


def write_if_changed(path, lines):
    """Write only when the non-header body changes. Returns True if wrote."""
    new_text = "\n".join(lines) + "\n"

    def body_of(text):
        return "\n".join(
            line for line in text.splitlines()
            if "UPDATED" not in line and "最后更新时间" not in line
        )

    if os.path.isfile(path):
        old_text = read_text(path)
        if body_of(old_text) == body_of(new_text):
            return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_text)
    return True


def render_readme(cat, chinese, rules, sources, included, excluded, now,
                  client, files, cat_id=None):
    cat_id = cat_id or cat
    title = chinese if chinese and not chinese.startswith("#") else cat
    lines = [
        f"# {title}",
        "",
        "## 前言",
        "",
        f"{cat} 规则由同步脚本自动生成，数据来自互联网公开的开源规则项目，"
        "分类与目录沿用 blackmatrix7/ios_rule_script 原版结构，"
        "本仓库（pronounAI 复刻）维护 Egern、QuantumultX、Surge、Loon 四个客户端。",
        "",
        "分流规则是互联网公共服务的域名和 IP 地址汇总，所有数据均收集自互联网公开信息，"
        "不代表我们支持或使用这些服务。请在符合当地法律法规的前提下使用。",
        "",
    ]
    if cat in CATEGORY_NOTES:
        lines += [CATEGORY_NOTES[cat], ""]
    lines += [
        "## 规则统计",
        "",
        f"最后更新时间：{now}",
        "",
        "| 类型 | 数量(条) |",
        "| ---- | ---- |",
    ]
    for rule_type, count in counts(rules):
        lines.append(f"| {rule_type} | {count} |")
    lines += [f"| TOTAL | {len(rules)} |", "", f"## {client}", "", "#### 规则链接", ""]
    for filename in files:
        lines.append(f"{RAW_BASE}/rule/{client}/{cat_id}/{filename}")
        lines.append("")
    if client == "Surge":
        lines += [
            "#### 使用说明",
            f"- {cat}.list 请使用 RULE-SET；带 _Domain 的分类需与 {cat}_Domain.list（DOMAIN-SET）共同使用，或直接用 {cat}_All.list 单独使用。",
            f"- {cat}_Resolve.list 与 {cat}.list 的区别仅在于 IP 规则不带 no-resolve。",
            "",
        ]
    elif client == "Loon":
        lines += [
            "#### 使用说明",
            f"- {cat}.list 为规则集；带 _Domain 的分类需与 {cat}_Domain.list 共同使用。",
            "",
        ]
    elif client == "Egern":
        lines += [
            "#### 使用说明",
            f"- 在 Egern 配置的 rules 中以 rule_set 引用 {cat}.yaml，并指定策略。",
            "",
        ]
    lines += ["## 子规则/排除规则", ""]
    if included:
        lines.append("当前分流规则已包含以下子规则，除非特殊需求否则不建议重复引用：")
        lines.append("")
        lines.append("| 子规则 |")
        lines.append("| ---- |")
        for sub in included:
            lines.append(f"| {sub} |")
        lines.append("")
    else:
        lines += ["当前分流规则，未包含其他子规则。", ""]
    if excluded:
        lines.append("当前分流规则已排除以下规则：")
        lines.append("")
        lines.append("| 排除规则 |")
        lines.append("| ---- |")
        for sub in excluded:
            lines.append(f"| {sub} |")
        lines.append("")
    lines += ["## 数据来源", ""]
    if sources:
        lines.append(f"《{title}》的数据来自以下链接，感谢开源规则作者的辛勤付出（排名不分先后）：")
        lines.append("")
        for url in sources:
            lines.append(f"- {url}")
        lines.append("")
    else:
        lines += [
            "该分类在原版中无公开上游来源，暂保留原版数据，待补充来源后自动更新。",
            "",
        ]
    return lines


def existing_variants(client, cat):
    name = cat_name(cat)
    directory = os.path.join(ROOT, "rule", client, cat)
    variants = []
    if os.path.isdir(directory):
        for filename in sorted(os.listdir(directory)):
            if filename.startswith(name) and filename.endswith(".list"):
                variants.append(filename[len(name):-len(".list")])
    return variants


def write_category(cat, meta, rules, now, dry_run):
    """Render one category for the four clients. Returns changed paths."""
    name = cat_name(cat)
    sources, included, excluded, chinese = meta
    changed = []
    non_domain = {(t, v) for t, v in rules
                  if t not in ("DOMAIN", "DOMAIN-SUFFIX")}
    no_ipv6 = {(t, v) for t, v in rules if t != "IP-CIDR6"}
    non_domain_no_ipv6 = {(t, v) for t, v in non_domain if t != "IP-CIDR6"}

    plans = {}
    for client in ("Surge", "Loon"):
        variants = existing_variants(client, cat)
        if not variants:
            variants = [""]
        drop = ("DOMAIN-WILDCARD", "DOMAIN-REGEX") + (
            ("GEOIP",) if client == "Surge" else ())
        split = "_Domain" in variants
        files = {}
        for variant in variants:
            if variant == "_Domain":
                files[f"{name}_Domain.list"] = render_domainset(name, rules, now)
            elif variant == "_All":
                files[f"{name}_All.list"] = render_typed(
                    name, rules, now, no_resolve=False, drop_types=drop)
            elif variant == "_All_No_Resolve":
                files[f"{name}_All_No_Resolve.list"] = render_typed(
                    name, rules, now, no_resolve=True, drop_types=drop)
            elif variant == "_Resolve":
                base = non_domain if split else rules
                files[f"{name}_Resolve.list"] = render_typed(
                    name, base, now, no_resolve=False, drop_types=drop)
            elif variant == "_No_IPv6":
                base = non_domain_no_ipv6 if split else no_ipv6
                files[f"{name}_No_IPv6.list"] = render_typed(
                    name, base, now, no_resolve=True, drop_types=drop)
            elif variant == "_No_IPv6_Resolve":
                base = non_domain_no_ipv6 if split else no_ipv6
                files[f"{name}_No_IPv6_Resolve.list"] = render_typed(
                    name, base, now, no_resolve=False, drop_types=drop)
            elif variant == "":
                base = non_domain if split else rules
                files[f"{name}.list"] = render_typed(
                    name, base, now, no_resolve=True, drop_types=drop)
        plans[client] = files
    qx_variants = existing_variants("QuantumultX", cat) or [""]
    qx_files = {}
    for variant in qx_variants:
        if variant == "_No_IPv6":
            qx_files[f"{name}_No_IPv6.list"] = render_qx(name, no_ipv6, now)
        elif variant == "":
            qx_files[f"{name}.list"] = render_qx(name, rules, now)
    plans["QuantumultX"] = qx_files
    plans["Egern"] = {f"{name}.yaml": render_egern(name, rules, now)}

    for client, files in plans.items():
        for filename, lines in files.items():
            path = os.path.join(ROOT, "rule", client, cat, filename)
            if dry_run:
                continue
            if write_if_changed(path, lines):
                changed.append(os.path.relpath(path, ROOT))
        readme = render_readme(name, chinese, rules, sources, included,
                               excluded, now, client, sorted(files), cat_id=cat)
        path = os.path.join(ROOT, "rule", client, cat, "README.md")
        if not dry_run and write_if_changed(path, readme):
            changed.append(os.path.relpath(path, ROOT))
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="fetch and compute only, write nothing")
    parser.add_argument("--only", default="",
                        help="comma-separated categories to process")
    args = parser.parse_args()

    now = datetime.datetime.now(
        datetime.timezone(datetime.timedelta(hours=8))
    ).strftime("%Y-%m-%d %H:%M:%S")
    cats = category_names()
    if args.only:
        wanted = {c.strip() for c in args.only.split(",") if c.strip()}
        cats = [c for c in cats if c in wanted or cat_name(c) in wanted]
    meta = {cat: parse_readme(cat) for cat in category_names()}
    for parent in AGGREGATE_PARENTS:
        if parent in meta:
            sources, included, excluded, chinese = meta[parent]
            children = [c for c in meta if c.startswith(parent + "/")]
            meta[parent] = (sources, included + children, excluded, chinese)
    legacy = {cat: legacy_rules(cat) for cat in category_names()}

    all_urls = sorted({url for cat in cats for url in meta[cat][0]})
    print(f"categories={len(cats)} unique_sources={len(all_urls)}")
    exception_urls = {url for cat in cats if cat in EXCEPTION_CATS
                      for url in meta[cat][0]}
    fetched, failures, raw_texts = {}, {}, {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        future_map = {pool.submit(fetch_url, url): url for url in all_urls}
        for future in concurrent.futures.as_completed(future_map):
            url = future_map[future]
            try:
                text = future.result()
                if url in exception_urls:
                    raw_texts[url] = text
                fetched[url] = parse_text(text, url)
            except Exception as e:  # noqa: BLE001
                failures[url] = f"{type(e).__name__}: {e}"
    print(f"sources_ok={len(fetched)} sources_failed={len(failures)}")
    for url, error in sorted(failures.items()):
        print(f"  FAIL {url} -> {error}")

    base, notes = {}, collections.defaultdict(list)
    for cat in cats:
        sources = meta[cat][0]
        if not sources:
            base[cat] = set(legacy[cat])
            notes[cat].append("no upstream source, legacy kept")
            continue
        merged = set()
        failed = [u for u in sources if u in failures]
        for url in sources:
            if cat in EXCEPTION_CATS and url in raw_texts:
                merged |= parse_adguard_exceptions(raw_texts[url])
            else:
                merged |= fetched.get(url, set())
        if failed:
            merged |= legacy[cat]
            notes[cat].append(f"{len(failed)} source(s) failed, legacy merged")
        base[cat] = merged

    final_cache, resolving = {}, set()
    name_to_id = {}
    for cat_id in sorted(legacy, key=lambda c: ("/" in c, c)):
        name_to_id.setdefault(cat_name(cat_id), cat_id)

    def resolve_id(sub):
        if sub in legacy:
            return sub
        return name_to_id.get(sub)

    def resolve(cat):
        if cat in final_cache:
            return final_cache[cat]
        if cat in resolving or cat not in base:
            return set(legacy.get(cat, set()))
        resolving.add(cat)
        rules = set(base[cat])
        _, included, excluded, _ = meta[cat]
        for sub in included:
            sub = resolve_id(sub)
            if sub and (sub in base or sub in legacy):
                rules |= resolve(sub) if sub in base else set(legacy[sub])
        for sub in excluded:
            sub = resolve_id(sub)
            if sub and (sub in base or sub in legacy):
                rules = subtract(
                    rules, resolve(sub) if sub in base else set(legacy[sub]))
        resolving.discard(cat)
        # The original generator hand-added client-specific rules
        # (process names, user agents, wildcards) that upstream sources
        # do not carry; keep those from the previous data.
        manual_types = ("PROCESS-NAME", "USER-AGENT", "GEOIP",
                        "DEST-PORT", "DOMAIN-WILDCARD", "IP-ASN")
        rules |= {(t, v) for t, v in legacy[cat] if t in manual_types}
        rules = prune(rules)
        old = prune(set(legacy[cat]))
        if len(old) > 20 and len(rules) < len(old) * 0.5:
            notes[cat].append(
                f"shrink guard: new={len(rules)} old={len(old)}, "
                "legacy merged instead of replaced")
            rules = prune(rules | old)
        final_cache[cat] = rules
        return rules

    changed_files = []
    stats = []
    for cat in cats:
        rules = resolve(cat)
        old_total = len(prune(set(legacy[cat])))
        stats.append((cat, old_total, len(rules)))
        changed_files += write_category(cat, meta[cat], rules, now,
                                        args.dry_run)

    grown = [(c, o, n) for c, o, n in stats if n > o]
    shrunk = [(c, o, n) for c, o, n in stats if n < o]
    print(f"categories_grown={len(grown)} categories_shrunk={len(shrunk)} "
          f"total_old={sum(o for _, o, _ in stats)} "
          f"total_new={sum(n for _, _, n in stats)}")
    for cat, old, new in sorted(shrunk, key=lambda x: x[2] - x[1])[:20]:
        print(f"  SHRUNK {cat}: {old} -> {new}")
    for cat in cats:
        for note in notes[cat]:
            print(f"  NOTE {cat}: {note}")
    print(f"changed_files={len(changed_files)}")
    for path in changed_files[:50]:
        print(f"  CHANGED {path}")
    if len(changed_files) > 50:
        print(f"  ... and {len(changed_files) - 50} more")
    return 0


if __name__ == "__main__":
    sys.exit(main())
