# Advertising

## 前言

Advertising 规则由同步脚本自动生成，数据来自互联网公开的开源规则项目，分类与目录沿用 blackmatrix7/ios_rule_script 原版结构，本仓库（pronounAI 复刻）维护 Egern、QuantumultX、Surge、Loon 四个客户端。

分流规则是互联网公共服务的域名和 IP 地址汇总，所有数据均收集自互联网公开信息，不代表我们支持或使用这些服务。请在符合当地法律法规的前提下使用。

## 规则统计

最后更新时间：2026-12-20 16:22:03

| 类型 | 数量(条) |
| ---- | ---- |
| DOMAIN | 3605 |
| DOMAIN-SUFFIX | 293998 |
| DOMAIN-KEYWORD | 122 |
| IP-CIDR | 450 |
| IP-CIDR6 | 1 |
| USER-AGENT | 1 |
| URL-REGEX | 15 |
| TOTAL | 298192 |

## Surge

#### 规则链接

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Advertising/Advertising.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Advertising/Advertising_All.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Advertising/Advertising_All_No_Resolve.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Advertising/Advertising_Domain.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/Advertising/Advertising_Resolve.list

#### 使用说明
- Advertising.list 请使用 RULE-SET；带 _Domain 的分类需与 Advertising_Domain.list（DOMAIN-SET）共同使用，或直接用 Advertising_All.list 单独使用。
- Advertising_Resolve.list 与 Advertising.list 的区别仅在于 IP 规则不带 no-resolve。

## 子规则/排除规则

当前分流规则已包含以下子规则，除非特殊需求否则不建议重复引用：

| 子规则 |
| ---- |
| AdvertisingLite |
| Hijacking |
| Privacy |

当前分流规则已排除以下规则：

| 排除规则 |
| ---- |
| Direct |

## 数据来源

《Advertising》的数据来自以下链接，感谢开源规则作者的辛勤付出（排名不分先后）：

- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/BanAD.list
- https://raw.githubusercontent.com/NobyDa/ND-AD/master/Surge/AD_Block.txt
- https://raw.githubusercontent.com/NobyDa/Script/master/Surge/AdRule.list
- https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/source/rule/Advertising/Advertising.list
- https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/source/rule/Advertising/LianXiangJia/LianXiangJia.list
- https://raw.githubusercontent.com/scomper/surge-list/master/reject.list
- https://raw.githubusercontent.com/scomper/surge-list/master/adblock.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/BanEasyList.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/BanEasyListChina.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/BanProgramAD.list
- https://raw.githubusercontent.com/limbopro/Adblock4limbo/main/Adblock4limbo.list
- https://raw.githubusercontent.com/Hackl0us/SS-Rule-Snippet/master/Rulesets/Surge/Custom/ad-domains.list
- https://raw.githubusercontent.com/Hackl0us/SS-Rule-Snippet/master/Rulesets/Surge/Custom/video-ad.list
- https://raw.githubusercontent.com/an0na/R/master/Filter/AdBlock.list
- https://raw.githubusercontent.com/sve1r/Rules-For-Quantumult-X/develop/Rules/Advertising/AdReject.list
- https://raw.githubusercontent.com/sve1r/Rules-For-Quantumult-X/develop/Rules/Advertising/Hijacking.list
- https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/BanEasyPrivacy.list
- https://raw.githubusercontent.com/yjqiang/surge_scripts/main/modules/hupu/hupu.sgmodule
- https://raw.githubusercontent.com/Loyalsoldier/clash-rules/release/reject.txt
- https://raw.githubusercontent.com/zqzess/rule_for_quantumultX/master/QuantumultX/rules/AdBlock.list

