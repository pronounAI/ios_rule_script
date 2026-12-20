# IPTVOther

## 前言

IPTVOther 规则由同步脚本自动生成，数据来自互联网公开的开源规则项目，分类与目录沿用 blackmatrix7/ios_rule_script 原版结构，本仓库（pronounAI 复刻）维护 Egern、QuantumultX、Surge、Loon 四个客户端。

分流规则是互联网公共服务的域名和 IP 地址汇总，所有数据均收集自互联网公开信息，不代表我们支持或使用这些服务。请在符合当地法律法规的前提下使用。

## 规则统计

最后更新时间：2026-12-20 16:22:03

| 类型 | 数量(条) |
| ---- | ---- |
| DOMAIN | 2299 |
| IP-CIDR | 515 |
| TOTAL | 2814 |

## Surge

#### 规则链接

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/IPTVOther/IPTVOther.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/IPTVOther/IPTVOther_All.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/IPTVOther/IPTVOther_All_No_Resolve.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/IPTVOther/IPTVOther_Domain.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/IPTVOther/IPTVOther_Resolve.list

#### 使用说明
- IPTVOther.list 请使用 RULE-SET；带 _Domain 的分类需与 IPTVOther_Domain.list（DOMAIN-SET）共同使用，或直接用 IPTVOther_All.list 单独使用。
- IPTVOther_Resolve.list 与 IPTVOther.list 的区别仅在于 IP 规则不带 no-resolve。

## 子规则/排除规则

当前分流规则，未包含其他子规则。

## 数据来源

《IPTVOther》的数据来自以下链接，感谢开源规则作者的辛勤付出（排名不分先后）：

- https://raw.githubusercontent.com/imDazui/Tvlist-awesome-m3u-m3u8/master/m3u/%E5%8F%B0%E6%B9%BE%E9%A6%99%E6%B8%AF%E6%BE%B3%E9%97%A82023.m3u
- https://raw.githubusercontent.com/imDazui/Tvlist-awesome-m3u-m3u8/master/m3u/%E5%9B%BD%E5%A4%96%E7%94%B5%E8%A7%86%E5%8F%B02023.m3u8

