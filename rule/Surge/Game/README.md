# ## 前言

## 前言

Game 规则由同步脚本自动生成，数据来自互联网公开的开源规则项目，分类与目录沿用 blackmatrix7/ios_rule_script 原版结构，本仓库（pronounAI 复刻）维护 Egern、QuantumultX、Surge、Loon 四个客户端。

分流规则是互联网公共服务的域名和 IP 地址汇总，所有数据均收集自互联网公开信息，不代表我们支持或使用这些服务。请在符合当地法律法规的前提下使用。

## 规则统计

最后更新时间：2026-12-20 11:36:26

| 类型 | 数量(条) |
| ---- | ---- |
| DOMAIN | 5 |
| DOMAIN-SUFFIX | 546 |
| DOMAIN-KEYWORD | 4 |
| IP-CIDR | 57 |
| TOTAL | 612 |

## Surge

#### 规则链接

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Game/Game.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Game/Game_Resolve.list

#### 使用说明
- Game.list 请使用 RULE-SET；带 _Domain 的分类需与 Game_Domain.list（DOMAIN-SET）共同使用，或直接用 Game_All.list 单独使用。
- Game_Resolve.list 与 Game.list 的区别仅在于 IP 规则不带 no-resolve。

## 子规则/排除规则

当前分流规则已包含以下子规则，除非特殊需求否则不建议重复引用：

| 子规则 |
| ---- |
| Battle |
| Blizzard |
| Classic |
| DiabloIII |
| EA |
| Epic |
| Garena |
| Gog |
| Hearthstone |
| HeroesoftheStorm |
| Nintendo |
| OP |
| Overwatch |
| PlayStation |
| Purikonejp |
| Riot |
| Rockstar |
| StarCraftII |
| Steam |
| SteamCN |
| Supercell |
| UBI |
| WildRift |
| WorldofWarcraft |
| Xbox |

## 数据来源

《## 前言》的数据来自以下链接，感谢开源规则作者的辛勤付出（排名不分先后）：

- https://raw.githubusercontent.com/sve1r/Rules-For-Quantumult-X/develop/Rules/Games/GamesAll.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/Blizzard.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/Steam.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/Steam.list
- https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/source/rule/Rockstar/Rockstar.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/Rockstar.list
- https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/source/rule/PlayStation/PlayStation.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/PlayStation.list
- https://raw.githubusercontent.com/sve1r/Rules-For-Quantumult-X/develop/Rules/Games/Epic.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/Epicgames.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/SteamCN.list
- https://raw.githubusercontent.com/sve1r/Rules-For-Quantumult-X/develop/Rules/Games/WildRift.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/EA.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/Garena.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/Gog.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/Nintendo.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/OP.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/Purikonejp.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/Riot.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/UBI.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Game/Xbox.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/PROXY/Garena.list
- https://raw.githubusercontent.com/dler-io/Rules/main/Clash/Provider/Steam.yaml
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Clash-RuleSet-Classical/PROXY/Garena.yaml
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/Blizzard.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/Epic.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/Xbox.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Providers/Ruleset/Blizzard.yaml
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Providers/Ruleset/Epic.yaml
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Providers/Ruleset/Steam.yaml
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Providers/Ruleset/SteamCN.yaml
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Providers/Ruleset/Xbox.yaml
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Providers/Ruleset/Nintendo.yaml
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/Nintendo.list

