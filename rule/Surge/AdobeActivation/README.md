# AdobeActivation

## 前言

AdobeActivation 规则由同步脚本自动生成，数据来自互联网公开的开源规则项目，分类与目录沿用 blackmatrix7/ios_rule_script 原版结构，本仓库（pronounAI 复刻）维护 Egern、QuantumultX、Surge、Loon 四个客户端。

分流规则是互联网公共服务的域名和 IP 地址汇总，所有数据均收集自互联网公开信息，不代表我们支持或使用这些服务。请在符合当地法律法规的前提下使用。

## 规则统计

最后更新时间：2026-12-20 11:06:43

| 类型 | 数量(条) |
| ---- | ---- |
| DOMAIN | 88 |
| IP-CIDR | 30 |
| TOTAL | 118 |

## Surge

#### 规则链接

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/AdobeActivation/AdobeActivation.list

https://raw.githubusercontent.com/pronounAI/ios_rule_script/master/rule/Surge/AdobeActivation/AdobeActivation_Resolve.list

#### 使用说明
- AdobeActivation.list 请使用 RULE-SET；带 _Domain 的分类需与 AdobeActivation_Domain.list（DOMAIN-SET）共同使用，或直接用 AdobeActivation_All.list 单独使用。
- AdobeActivation_Resolve.list 与 AdobeActivation.list 的区别仅在于 IP 规则不带 no-resolve。

## 子规则/排除规则

当前分流规则，未包含其他子规则。

## 数据来源

该分类在原版中无公开上游来源，暂保留原版数据，待补充来源后自动更新。

