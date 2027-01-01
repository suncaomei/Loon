# Loon 个人配置与分流规则

[![配置校验](https://github.com/suncaomei/Loon/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/suncaomei/Loon/actions/workflows/validate.yml)
[![上游同步](https://github.com/suncaomei/Loon/actions/workflows/sync.yml/badge.svg?branch=main)](https://github.com/suncaomei/Loon/actions/workflows/sync.yml)
[上游对照](Docs/QuixoticHeart.md) · [更新日志](CHANGELOG.md) · [使用说明](Docs/配置说明.md) · [实机验收](Docs/实机验收.md)

按应用和地区选择出口，独立管理 DNS、广告拦截和工具插件。配置不含节点，需自行添加订阅。默认使用 IPv4。实机兼容性仍待验证。

## 快速开始

**[在 Loon 中导入主配置](https://www.nsloon.com/openloon/import?sub=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2FConfig%2FLoon.lcf)** · [主配置原文](https://raw.githubusercontent.com/suncaomei/Loon/main/Config/Loon.lcf) · [导入图标集](https://www.nsloon.com/openloon/import?iconset=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Ficon%2Ficons.json) · [图标清单](https://raw.githubusercontent.com/suncaomei/Loon/main/icon/icons.json)

1. 保留正在使用的配置，在 iPhone Safari 中打开导入链接。若未唤起 Loon，复制原文地址，在 Loon 中添加远程配置。
2. 在设备上添加节点订阅，名称自定。更新节点、规则、插件、GeoIP 和 ASN 数据库。
3. 切换到规则模式，检查地区节点并测速。确认「默认代理」和「最终兜底」选择符合预期。已导入主配置时无需重复安装下方资源。

**解密提醒**　基础 DNS 分流和域名拦截无需 MitM。使用 Sub-Store 管理页面或 HTTPS 重写前，请核对解密主机。全部插件默认开启，包括银行插件。无需解密银行流量时，请先停用邮储和中信插件。不要上传订阅、CA 私钥、证书密码或完整请求日志。

<!-- catalog:start -->
## 资源概览

| 规则集 | 生效规则 | 策略组 | 插件 | DNS 映射 | 图标 |
| --- | ---: | ---: | --- | ---: | ---: |
| 27 / 29 开启 | 378988 | 17 | 24 个仓库插件 + 0 个外部插件，合计开启 24 个 | 59 | 2274 |

统计依据为主配置的默认开关。生效规则只计已启用的远程规则集和仓库插件中的分流条目，不含 FINAL、重写、Host 或外部插件的内部规则。共跟踪 72 个上游文件。

<details>
<summary>分流规则 · 按主配置顺序查看 29 个规则集</summary>

单独导入后，在 Loon 中按表格选择策略。若缺少对应地区的节点，先改用可用策略。

| 规则集 | 条数 | 策略 | 默认 | 订阅 |
| --- | ---: | --- | --- | --- |
| [局域网](rules/LAN.lsr) | 148 | DIRECT | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FLAN.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/LAN.lsr) |
| [人工智能](rules/AI.lsr) | 538 | 美国时延优选 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FAI.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/AI.lsr) |
| [Telegram](rules/Telegram.lsr) | 45 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FTelegram.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Telegram.lsr) |
| [TikTok](rules/TikTok.lsr) | 93 | 新国时延优选 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FTikTok.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/TikTok.lsr) |
| [Apple推送](rules/ApplePush.lsr) | 6 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FApplePush.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/ApplePush.lsr) |
| [游戏下载](rules/GameDownload.lsr) | 6240 | DIRECT | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FGameDownload.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/GameDownload.lsr) |
| [YouTube](rules/YouTube.lsr) | 188 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FYouTube.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/YouTube.lsr) |
| [GitHub](rules/GitHub.lsr) | 47 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FGitHub.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/GitHub.lsr) |
| [微信](rules/WeChat.lsr) | 8 | DIRECT | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FWeChat.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/WeChat.lsr) |
| [哔哩哔哩](rules/Bilibili.lsr) | 40 | DIRECT | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FBilibili.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Bilibili.lsr) |
| [Netflix](rules/Netflix.lsr) | 61 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FNetflix.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Netflix.lsr) |
| [Disney+](rules/DisneyPlus.lsr) | 222 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FDisneyPlus.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/DisneyPlus.lsr) |
| [HBO与Max](rules/HBO.lsr) | 65 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FHBO.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/HBO.lsr) |
| [巴哈姆特](rules/Bahamut.lsr) | 5 | 台湾时延优选 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FBahamut.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Bahamut.lsr) |
| [MyTVSuper](rules/MyTVSuper.lsr) | 2 | 香港时延优选 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FMyTVSuper.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/MyTVSuper.lsr) |
| [Steam](rules/Steam.lsr) | 33 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FSteam.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Steam.lsr) |
| [Epic](rules/Epic.lsr) | 4 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FEpic.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Epic.lsr) |
| [Xbox](rules/Xbox.lsr) | 5 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FXbox.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Xbox.lsr) |
| [PlayStation](rules/PlayStation.lsr) | 4 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FPlayStation.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/PlayStation.lsr) |
| [Meta](rules/Facebook.lsr) | 173 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FFacebook.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Facebook.lsr) |
| [X与Twitter](rules/Twitter.lsr) | 12 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FTwitter.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Twitter.lsr) |
| [学术资源](rules/Scholar.lsr) | 11 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FScholar.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Scholar.lsr) |
| [加密资产](rules/Crypto.lsr) | 415 | 默认代理 | 关 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FCrypto.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Crypto.lsr) |
| [测速平台](rules/Speedtest.lsr) | 9725 | 全球手动策略 | 关 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FSpeedtest.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Speedtest.lsr) |
| [Google](rules/Google.lsr) | 3606 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FGoogle.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Google.lsr) |
| [Apple](rules/Apple.lsr) | 1353 | DIRECT | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FApple.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Apple.lsr) |
| [Microsoft](rules/Microsoft.lsr) | 446 | DIRECT | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FMicrosoft.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Microsoft.lsr) |
| [国际服务](rules/Global.lsr) | 22365 | 默认代理 | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FGlobal.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Global.lsr) |
| [国内直连](rules/China.lsr) | 114260 | DIRECT | 开 | [导入](https://www.nsloon.com/openloon/import?rules=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Frules%2FChina.lsr) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/China.lsr) |

</details>

<details>
<summary>插件 · 查看 24 项的开关、解密要求和安装链接</summary>

单独安装时请核对 PROXY 映射。需要 MitM 的插件会解密其声明主机上的流量。

| 插件 | 默认 | MitM | PROXY 映射 | 安装 |
| --- | --- | --- | --- | --- |
| [DNS 分流](plugins/DNS_Enhanced.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FDNS_Enhanced.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/DNS_Enhanced.lpx) |
| [HTTPDNS 精确拦截](plugins/Block_HTTPDNS.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FBlock_HTTPDNS.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Block_HTTPDNS.lpx) |
| [广告域名拦截](plugins/Block_Ads.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FBlock_Ads.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Block_Ads.lpx) |
| [国内运营商 ASN 直连补充](plugins/ASN_CN.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FASN_CN.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/ASN_CN.lpx) |
| [HTTPDNS 指定 IP 拦截](plugins/Block_HTTPDNS_IP.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FBlock_HTTPDNS_IP.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Block_HTTPDNS_IP.lpx) |
| [可选统计与追踪拦截](plugins/Block_Ads_Enhanced.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FBlock_Ads_Enhanced.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Block_Ads_Enhanced.lpx) |
| [铁路 12306 广告主机](plugins/Clean_12306.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_12306.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_12306.lpx) |
| [QQ 系广告投放补充](plugins/Clean_QQ.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_QQ.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_QQ.lpx) |
| [京东广告投放](plugins/Clean_JD.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_JD.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_JD.lpx) |
| [微博开屏广告](plugins/Clean_Weibo.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_Weibo.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_Weibo.lpx) |
| [微信公众号广告](plugins/Clean_WeChat.lpx) | 开 | 需要 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_WeChat.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_WeChat.lpx) |
| [哔哩哔哩开屏广告](plugins/Clean_Bilibili.lpx) | 开 | 需要 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_Bilibili.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_Bilibili.lpx) |
| [高德地图开屏广告](plugins/Clean_Amap.lpx) | 开 | 需要 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_Amap.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_Amap.lpx) |
| [闲鱼开屏广告](plugins/Clean_Goofish.lpx) | 开 | 需要 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_Goofish.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_Goofish.lpx) |
| [淘宝广告接口](plugins/Clean_Taobao.lpx) | 开 | 需要 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_Taobao.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_Taobao.lpx) |
| [百度地图广告接口](plugins/Clean_BaiduMap.lpx) | 开 | 需要 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_BaiduMap.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_BaiduMap.lpx) |
| [邮储银行去广告](plugins/Clean_PSBC.lpx) | 开 | 需要 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_PSBC.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_PSBC.lpx) |
| [中信银行去广告](plugins/Clean_CITIC.lpx) | 开 | 需要 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FClean_CITIC.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Clean_CITIC.lpx) |
| [Safari 快捷搜索](plugins/QuickSearch.lpx) | 开 | 需要 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FQuickSearch.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/QuickSearch.lpx) |
| [Script Hub: 重写 & 规则集转换](plugins/Script-Hub.lpx) | 开 | 需要 | 默认代理 | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FScript-Hub.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Script-Hub.lpx) |
| [BoxJs](plugins/BoxJS.lpx) | 开 | 需要 | 默认代理 | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FBoxJS.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/BoxJS.lpx) |
| [节点检测工具](plugins/Node_detection_tool.lpx) | 开 | 无需 | — | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FNode_detection_tool.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Node_detection_tool.lpx) |
| [TestFlight 安装地区](plugins/TestFlightRegionUnlock.lpx) | 开 | 需要 | 默认代理 | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FTestFlightRegionUnlock.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/TestFlightRegionUnlock.lpx) |
| [Sub-Store](plugins/Sub-Store.lpx) | 开 | 需要 | 兜底后备策略 | [导入](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Fsuncaomei%2FLoon%2Fmain%2Fplugins%2FSub-Store.lpx) · [原文](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/Sub-Store.lpx) |

</details>
<!-- catalog:end -->

## 按需调整

| 我想做什么 | 从这里开始 |
| --- | --- |
| 调整 AI、流媒体、游戏平台或下载出口 | [分流策略与插件开关](Docs/分流与插件.md) |
| 使用快捷搜索、Script-Hub、节点检测、BoxJS 或 TestFlight | [功能插件说明](Docs/功能插件.md) |
| 排查 DNS、广告误拦或业务出口 | [iPhone 实机验收清单](Docs/实机验收.md) |
| 添加个人规则、排除上游条目或更新统计 | [开发指南](Docs/开发指南.md) · [自动更新](Docs/自动更新.md) |

## 维护与来源

北京时间每天 04:23 计划检查上游。有变化时生成 PR，人工审核合并后再更新设备上的远程资源。Script-Hub、BoxJS、Sub-Store 和 Sub-Store 解析器均从本仓库更新。第三方网页与运行时服务仍需联网。

[资源统计](Docs/stats.json) · [上游摘要](sources/versions.json) · [示例文件](examples/) · [Loon 官方文档](https://nsloon.app/docs/intro)

感谢 QuixoticHeart、VPSDance、ACL4SSR、VirgilClyne、Sub-Store、Script-Hub、BoxJS 及图标作者。图标来自 [luestr/IconResource](https://github.com/luestr/IconResource)（[CC BY-NC-SA 4.0](icon/LICENSE)）、[Orz-3/mini](https://github.com/Orz-3/mini) 与 [WHATSINStash](https://github.com/shindgewongxj/WHATSINStash)。各资源的许可范围见[来源及许可](Docs/来源及许可.md)。
