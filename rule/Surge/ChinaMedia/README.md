# ChinaMedia

## 前言

ChinaMedia 规则由同步脚本自动生成，数据来自互联网公开的开源规则项目，分类与目录沿用 blackmatrix7/ios_rule_script 原版结构，本仓库（pronounAI 复刻）维护 Egern、QuantumultX、Surge、Loon 四个客户端。

分流规则是互联网公共服务的域名和 IP 地址汇总，所有数据均收集自互联网公开信息，不代表我们支持或使用这些服务。请在符合当地法律法规的前提下使用。

## 规则统计

最后更新时间：2026-12-20 11:06:43

| 类型 | 数量(条) |
| ---- | ---- |
| DOMAIN | 67 |
| DOMAIN-SUFFIX | 259 |
| DOMAIN-KEYWORD | 2 |
| IP-CIDR | 55 |
| IP-CIDR6 | 29 |
| PROCESS-NAME | 6 |
| USER-AGENT | 36 |
| TOTAL | 454 |

## Surge

#### 规则链接

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/ChinaMedia/ChinaMedia.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/ChinaMedia/ChinaMedia_Resolve.list

#### 使用说明
- ChinaMedia.list 请使用 RULE-SET；带 _Domain 的分类需与 ChinaMedia_Domain.list（DOMAIN-SET）共同使用，或直接用 ChinaMedia_All.list 单独使用。
- ChinaMedia_Resolve.list 与 ChinaMedia.list 的区别仅在于 IP 规则不带 no-resolve。

## 子规则/排除规则

当前分流规则已包含以下子规则，除非特殊需求否则不建议重复引用：

| 子规则 |
| ---- |
| BiliBili |
| CCTV |

## 数据来源

《ChinaMedia》的数据来自以下链接，感谢开源规则作者的辛勤付出（排名不分先后）：

- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Domestic-Services/BiliBili.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/CCTV.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Domestic-Services/CCTV.list
- https://raw.githubusercontent.com/sve1r/Rules-For-Quantumult-X/develop/Rules/Media/DomesticMedia.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/Bilibili.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Providers/Ruleset/Bilibili.yaml
- https://raw.githubusercontent.com/zqzess/rule_for_quantumultX/master/QuantumultX/rules/CMedia.list
- https://ruleset.isagood.day/bilibili.conf

