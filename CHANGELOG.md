# 更新日志

[返回首页](README.md) · [完整提交历史](https://github.com/suncaomei/Loon/commits/main/)

## 资源变更

按北京时间记录资源快照。上游文件变化只说明内容摘要改变，官方订阅由 Loon 直接更新。

<!-- updates -->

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
