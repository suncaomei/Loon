# QuixoticHeart 分流对照

[55 × 29 交叉对照表](QuixoticHeart.csv) 按规则全文相同计算交集。基线包含个人条目与独立专项源。每次同步从同一份上游压缩包生成，按下表顺序处理。默认去向之外，游戏、社交与学术域名按服务细分。没有净新增的清单仍参与每日比较。

已覆盖包括个人条目、已有父域及前面已接收的相同条目。过滤包括排除项、会扩大既有子域范围的后缀、关键词、进程、通配符及未采用的 IP 类型。交集是独立对照值，不参与合计。数量不代表已通过设备测试。

| 上游 | 默认去向 | 输入 | 与基线交集 | 已覆盖 | 过滤 | 净新增 | 新增分配 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [private](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/private.list) | LAN | 160 | 15 | 19 | 21 | 120 | LAN 120 |
| [telegram](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/telegram.list) | Telegram | 44 | 26 | 26 | 4 | 14 | Telegram 14 |
| [tiktok](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/tiktok.list) | TikTok | 121 | 31 | 68 | 22 | 31 | TikTok 31 |
| [apns](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/apns.list) | ApplePush | 13 | 1 | 3 | 5 | 5 | ApplePush 5 |
| [ai](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/ai.list) | AI | 293 | 233 | 253 | 15 | 25 | AI 25 |
| [youtube](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/youtube.list) | YouTube | 178 | 12 | 16 | 1 | 161 | YouTube 161 |
| [gits](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/gits.list) | GitHub | 71 | 14 | 34 | 1 | 36 | GitHub 36 |
| [bilibili](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/bilibili.list) | Bilibili | 53 | 9 | 22 | 0 | 31 | Bilibili 31 |
| [bahamut](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/bahamut.list) | Bahamut | 5 | 2 | 2 | 0 | 3 | Bahamut 3 |
| [disney](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/disney.list) | DisneyPlus | 222 | 4 | 4 | 1 | 217 | DisneyPlus 217 |
| [hbo](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/hbo.list) | HBO | 65 | 7 | 7 | 1 | 57 | HBO 57 |
| [netflix](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/netflix.list) | Netflix | 146 | 8 | 8 | 86 | 52 | Netflix 52 |
| [mytvsuper](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/mytvsuper.list) | MyTVSuper | 1 | 1 | 1 | 0 | 0 |  |
| [crypto](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/crypto.list) | Crypto | 423 | 8 | 10 | 7 | 406 | Crypto 406 |
| [speedtest](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/speedtest.list) | Speedtest | 9746 | 3 | 19 | 12 | 9715 | Speedtest 9715 |
| [googlefcm](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/googlefcm.list) | Google | 12 | 0 | 12 | 0 | 0 |  |
| [apple-cn](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/apple-cn.list) | Apple | 169 | 1 | 159 | 0 | 10 | Apple 10 |
| [microsoft-cn](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/microsoft-cn.list) | Microsoft | 189 | 0 | 157 | 0 | 32 | Microsoft 32 |
| [onedrive](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/onedrive.list) | Microsoft | 11 | 1 | 3 | 0 | 8 | Microsoft 8 |
| [games-cn](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/games-cn.list) | China | 406 | 1 | 92 | 0 | 314 | China 314 |
| [douyin](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/douyin.list) | China | 46 | 2 | 3 | 3 | 40 | China 40 |
| [socialmedia-cn](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/socialmedia-cn.list) | China | 53 | 5 | 19 | 3 | 31 | China 31 |
| [iplocation-direct](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/iplocation-direct.list) | China | 25 | 2 | 19 | 1 | 5 | China 5 |
| [cn](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/cn.list) | China | 105982 | 52 | 432 | 71 | 105479 | China 105479 |
| [cncidr](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/cncidr.list) | China | 18918 | 0 | 6 | 11750 | 7162 | China 7162 |
| [cncidr-resolve](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/cncidr-resolve.list) | China | 18918 | 0 | 7168 | 11750 | 0 |  |
| [apple-proxy](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/apple-proxy.list) | Global | 37 | 2 | 33 | 0 | 4 | Global 4 |
| [apple-tv](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/apple-tv.list) | Global | 8 | 0 | 8 | 0 | 0 |  |
| [abema](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/abema.list) | Global | 21 | 0 | 0 | 0 | 21 | Global 21 |
| [dazn](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/dazn.list) | Global | 8 | 0 | 0 | 0 | 8 | Global 8 |
| [dmm](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/dmm.list) | Global | 17 | 0 | 1 | 0 | 16 | Global 16 |
| [hulu](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/hulu.list) | Global | 48 | 0 | 48 | 0 | 0 |  |
| [niconico](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/niconico.list) | Global | 10 | 0 | 0 | 1 | 9 | Global 9 |
| [primevideo](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/primevideo.list) | Global | 24 | 0 | 2 | 0 | 22 | Global 22 |
| [spotify](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/spotify.list) | Global | 25 | 2 | 2 | 0 | 23 | Global 23 |
| [talkatone](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/talkatone.list) | Global | 17 | 1 | 4 | 0 | 13 | Global 13 |
| [twitch](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/twitch.list) | Global | 35 | 2 | 2 | 0 | 33 | Global 33 |
| [paypal](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/paypal.list) | Global | 245 | 0 | 12 | 0 | 233 | Global 233 |
| [iplocation-proxy](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/iplocation-proxy.list) | Global | 165 | 6 | 108 | 17 | 40 | Global 40 |
| [cdn](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/cdn.list) | GameDownload | 6840 | 56 | 503 | 125 | 6212 | GameDownload 6212 |
| [httpdns](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/httpdns.list) | Block_HTTPDNS | 101 | 0 | 56 | 43 | 2 | Block_HTTPDNS 2 |
| [adrules](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/adrules.list) | Block_Ads | 231313 | 2 | 5967 | 504 | 224842 | Block_Ads 224842 |
| [apple](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/apple.list) | Apple | 1435 | 12 | 95 | 10 | 1330 | Apple 1330 |
| [microsoft](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/microsoft.list) | Microsoft | 642 | 38 | 221 | 38 | 383 | Microsoft 383 |
| [google](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/google.list) | Google | 7550 | 32 | 260 | 3693 | 3597 | Google 3597 |
| [games](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/games.list) | Global | 1320 | 25 | 503 | 61 | 756 | GameDownload 1、Global 731、Steam 24 |
| [socialmedia](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/socialmedia.list) | Global | 863 | 50 | 82 | 74 | 707 | Facebook 160、Global 541、Twitter 6 |
| [dmca](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/dmca.list) | China | 1368 | 0 | 92 | 120 | 1156 | China 1156 |
| [finance](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/finance.list) | Global | 1272 | 0 | 271 | 57 | 944 | Global 944 |
| [ecommerce](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/ecommerce.list) | Global | 1517 | 3 | 169 | 176 | 1172 | Global 1172 |
| [forum](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/forum.list) | Global | 113 | 6 | 16 | 18 | 79 | Global 79 |
| [cloudflare](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/cloudflare.list) | Global | 990 | 0 | 80 | 81 | 829 | Global 829 |
| [gfw](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/gfw.list) | Global | 4591 | 162 | 757 | 485 | 3349 | Global 3349 |
| [proxy](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/proxy.list) | Global | 26863 | 384 | 11006 | 2082 | 13775 | Global 13775 |
| [tld-proxy](https://raw.githubusercontent.com/QuixoticHeart/rule-set/ruleset/loon/tld-proxy.list) | Global | 817 | 0 | 0 | 326 | 491 | Global 491 |

## 本仓库业务规则集

| 文件 | 基线 | 净新增 | 合计 |
| --- | ---: | ---: | ---: |
| [AI](../rules/AI.lsr) | 476 | 25 | 501 |
| [Apple](../rules/Apple.lsr) | 12 | 1340 | 1352 |
| [ApplePush](../rules/ApplePush.lsr) | 1 | 5 | 6 |
| [Bahamut](../rules/Bahamut.lsr) | 2 | 3 | 5 |
| [Bilibili](../rules/Bilibili.lsr) | 9 | 31 | 40 |
| [China](../rules/China.lsr) | 42 | 114187 | 114229 |
| [Crypto](../rules/Crypto.lsr) | 8 | 406 | 414 |
| [DisneyPlus](../rules/DisneyPlus.lsr) | 5 | 217 | 222 |
| [Epic](../rules/Epic.lsr) | 4 | 0 | 4 |
| [Facebook](../rules/Facebook.lsr) | 13 | 160 | 173 |
| [GameDownload](../rules/GameDownload.lsr) | 23 | 6213 | 6236 |
| [GitHub](../rules/GitHub.lsr) | 11 | 36 | 47 |
| [Global](../rules/Global.lsr) | 26 | 22333 | 22359 |
| [Google](../rules/Google.lsr) | 20 | 3597 | 3617 |
| [HBO](../rules/HBO.lsr) | 7 | 57 | 64 |
| [LAN](../rules/LAN.lsr) | 28 | 120 | 148 |
| [Microsoft](../rules/Microsoft.lsr) | 20 | 423 | 443 |
| [MyTVSuper](../rules/MyTVSuper.lsr) | 2 | 0 | 2 |
| [Netflix](../rules/Netflix.lsr) | 9 | 52 | 61 |
| [PlayStation](../rules/PlayStation.lsr) | 4 | 0 | 4 |
| [Scholar](../rules/Scholar.lsr) | 11 | 0 | 11 |
| [Speedtest](../rules/Speedtest.lsr) | 3 | 9715 | 9718 |
| [Steam](../rules/Steam.lsr) | 9 | 24 | 33 |
| [Telegram](../rules/Telegram.lsr) | 31 | 14 | 45 |
| [TikTok](../rules/TikTok.lsr) | 62 | 31 | 93 |
| [Twitter](../rules/Twitter.lsr) | 6 | 6 | 12 |
| [WeChat](../rules/WeChat.lsr) | 8 | 0 | 8 |
| [Xbox](../rules/Xbox.lsr) | 5 | 0 | 5 |
| [YouTube](../rules/YouTube.lsr) | 13 | 161 | 174 |
