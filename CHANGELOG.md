# 更新日志

[返回首页](README.md) · [完整提交历史](https://github.com/suncaomei/Loon/commits/main/)

## 资源变更

按北京时间记录资源快照。上游文件变化只说明内容摘要改变，官方订阅由 Loon 直接更新。

<!-- updates -->

<!-- inventory b695440c5ae395d62e83c646c8104b8b961c785cafc08182cab71afd84781a25 -->
### 2026-12-28 · 资源变更

- 仓库文件：更新 Config/Loon.lcf、新增 plugins/BoxJS.lpx、新增 plugins/Script-Hub.lpx、新增 plugins/Sub-Store.lpx、新增 scripts/vendor/Rewrite-Parser.js、新增 scripts/vendor/chavy.boxjs.js、新增 scripts/vendor/cron-sync-artifacts.min.js、新增 scripts/vendor/rule-parser.js、新增 scripts/vendor/script-converter.js、新增 scripts/vendor/script-hub.js、新增 scripts/vendor/sub-store-0.min.js、新增 scripts/vendor/sub-store-1.min.js、新增 scripts/vendor/sub-store-parser.loon.min.js。
- 上游文件：新增 script-hub.loon.plugin、新增 boxjs.rewrite.loon.plugin、新增 Loon.plugin、新增 cron-sync-artifacts.min.js、新增 sub-store-0.min.js、新增 sub-store-1.min.js、新增 sub-store-parser.loon.min.js。
- 启用规则 1543 → 1547，仓库插件 21 → 24。

<!-- inventory d2ea534c6b403ffddacd25cc4893859d3f48e47237129ca8c98ca94ff60a418f -->
### 2026-12-28 · 资源变更

- 仓库文件：更新 plugins/Block_Ads.lpx、更新 plugins/Block_HTTPDNS.lpx、更新 rules/AI.lsr、更新 rules/Telegram.lsr、更新 rules/TikTok.lsr。
- 上游文件：移除 BlockAdvertisers.lpx、移除 Block_HTTPDNS.lpx、移除 AI.lsr、移除 TikTok.lsr、新增 BanAD.list、新增 global.list、移除 ASN.Telegram.list、移除 Telegram.lsr。
- 启用规则 759 → 1543。

<!-- inventory 8e30007fdaeb4f54a660b6765565538af309461cf94897ae32d042f9882e2cf1 -->
### 2026-12-28 · 资源变更

- 仓库文件：更新 Config/Loon.lcf、更新 plugins/ASN_CN.lpx、移除 plugins/BoxJs.lpx、更新 plugins/Clean_CITIC.lpx、更新 plugins/Clean_PSBC.lpx、移除 plugins/Script-Hub.lpx。
- 启用规则 707 → 759，仓库插件 23 → 21，启用插件 4 → 24。

<!-- inventory 694b8d0c225502cf4268c7154a739a88ef1ab826b59881bc305c748d110bb207 -->
### 2026-12-28 · 首次统计

- 29 个规则集，707 条生效规则，23 个仓库插件，59 条 DNS 映射。

## 开发里程碑

### 2026-12-28

- 将四个初始化示例移到 [examples](examples/)。原来单独订阅示例的用户需更换路径，正式规则和插件的地址保持不变。
- README 提供主配置、图标、分流及插件的导入链接。新增资源统计和自动变更记录。
- [加入五个可选功能插件](https://github.com/suncaomei/Loon/commit/ba1cb00)，默认关闭。节点检测脚本使用模拟响应测试。

### 2026-12-27

- [整理主配置与解密范围](https://github.com/suncaomei/Loon/commit/0bc2036)，保留证书校验，关闭演示脚本。
- [加入独立只读校验和设备验收清单](https://github.com/suncaomei/Loon/commit/8e38987)。
- [完善 DNS、ASN、应用分流和广告拦截](https://github.com/suncaomei/Loon/commit/78cf58c)。
- [首次公开主配置、图标和同步工作流](https://github.com/suncaomei/Loon/commit/5ee8294)。
