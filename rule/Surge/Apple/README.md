# Apple

## 前言

Apple 规则由同步脚本自动生成，数据来自互联网公开的开源规则项目，分类与目录沿用 blackmatrix7/ios_rule_script 原版结构，本仓库（pronounAI 复刻）维护 Egern、QuantumultX、Surge、Loon 四个客户端。

分流规则是互联网公共服务的域名和 IP 地址汇总，所有数据均收集自互联网公开信息，不代表我们支持或使用这些服务。请在符合当地法律法规的前提下使用。

## 规则统计

最后更新时间：2026-12-20 16:17:39

| 类型 | 数量(条) |
| ---- | ---- |
| DOMAIN | 9 |
| DOMAIN-SUFFIX | 1551 |
| DOMAIN-KEYWORD | 9 |
| DOMAIN-WILDCARD | 15 |
| IP-CIDR | 10 |
| IP-CIDR6 | 3 |
| PROCESS-NAME | 13 |
| USER-AGENT | 23 |
| TOTAL | 1633 |

## Surge

#### 规则链接

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Apple/Apple.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Apple/Apple_All.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Apple/Apple_All_No_Resolve.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Apple/Apple_Domain.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Apple/Apple_Resolve.list

#### 使用说明
- Apple.list 请使用 RULE-SET；带 _Domain 的分类需与 Apple_Domain.list（DOMAIN-SET）共同使用，或直接用 Apple_All.list 单独使用。
- Apple_Resolve.list 与 Apple.list 的区别仅在于 IP 规则不带 no-resolve。

## 子规则/排除规则

当前分流规则已包含以下子规则，除非特殊需求否则不建议重复引用：

| 子规则 |
| ---- |
| AppStore |
| AppleFirmware |
| AppleHardware |
| AppleMail |
| AppleMedia |
| AppleMusic |
| AppleNews |
| AppleProxy |
| AppleTV |
| FindMy |
| FitnessPlus |
| Siri |
| TestFlight |
| iCloud |
| iCloudPrivateRelay |

## 数据来源

《Apple》的数据来自以下链接，感谢开源规则作者的辛勤付出（排名不分先后）：

- https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/classical/apple.yaml
- https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/source/rule/AppStore/AppStore.list
- https://raw.githubusercontent.com/Loyalsoldier/surge-rules/release/ruleset/icloud.txt
- https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/source/rule/TestFlight/TestFlight.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/AppleNews.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/AppleTV.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/Apple.list
- https://raw.githubusercontent.com/Loyalsoldier/surge-rules/release/ruleset/apple.txt
- https://raw.githubusercontent.com/GeQ1an/Rules/master/QuantumultX/Filter/Apple.list
- https://raw.githubusercontent.com/sve1r/Rules-For-Quantumult-X/develop/Rules/Services/Apple.list
- https://raw.githubusercontent.com/Hackl0us/SS-Rule-Snippet/master/Rulesets/Surge/Basic/Apple-proxy.list
- https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/source/rule/AppleBlock/AppleBlock.list
- https://raw.githubusercontent.com/Loyalsoldier/clash-rules/release/apple.txt
- https://raw.githubusercontent.com/Loyalsoldier/clash-rules/release/icloud.txt
- https://raw.githubusercontent.com/dler-io/Rules/main/Clash/Provider/Apple.yaml
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Apple/AppleFirmware.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Apple/AppleHardware.list
- https://raw.githubusercontent.com/LM-Firefly/Rules/master/Apple/AppleMedia.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Providers/Ruleset/Apple.yaml
- https://raw.githubusercontent.com/zqzess/rule_for_quantumultX/master/QuantumultX/rules/Apple.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Providers/Ruleset/AppleNews.yaml
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Providers/Ruleset/AppleTV.yaml

