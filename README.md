# 我的 Loon 规则与插件

[主配置](Config/Loon.lcf) · [分流与插件说明](Docs/分流与插件.md) · [功能插件](Docs/功能插件.md) · [业务规则](rules/) · [插件](plugins/)

[上游维护说明](Docs/自动更新.md) · [上游版本](sources/versions.json) · [iPhone 实机验收清单](Docs/实机验收.md)

[来源及许可](Docs/来源及许可.md) · [图标库](icon/) · [全部图标订阅](https://raw.githubusercontent.com/suncaomei/Loon/main/icon/icons.json)

图标来自 [Orz-3/mini](https://github.com/Orz-3/mini)、[luestr/IconResource](https://github.com/luestr/IconResource)（[CC BY-NC-SA 4.0](icon/LICENSE)）和 [WHATSINStash](https://github.com/shindgewongxj/WHATSINStash)（后备策略）。[统一清单](icon/icons.json)按图片路径去重，同名图标以分类和尺寸区分。Orz-3 和后备图标使用上游链接，IconResource 图标保留原许可。

个人主配置见 [Loon.lcf](Config/Loon.lcf)。导入后添加一个或多个节点订阅，名称自定。先阅读[原配置对比、策略说明与测试步骤](Docs/配置说明.md)。

这里维护个人分流规则和插件。示例可以单独添加到现有 Loon 配置中，无需替换主配置或开启 MitM。

## 单独测试仓库中的示例规则

1. 在 Sourcetree 中将 `main` 推送到 `origin`。下方订阅地址按当前 GitHub 仓库生成。先用无痕窗口打开链接，确认能直接看到文件正文。私有仓库可改用本地导入，请勿把访问令牌写入链接。
2. 复制下表中「拒绝」的订阅链接，在 Loon 的远程规则中添加订阅，选择 `REJECT`，更新并启用。
3. 切换到规则模式，访问 `https://example.net/`，在请求记录中查看是否命中这条拒绝规则。若命中了其他规则，检查规则顺序。测试结束后停用该订阅即可。

## 分流规则

| 用途 | 仓库文件 | 订阅链接（复制链接地址） | 在 Loon 中选择的策略 |
| --- | --- | --- | --- |
| 直连 | [Direct.list](rules/Direct.list) | [直连](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Direct.list) | `DIRECT` |
| 代理 | [Proxy.list](rules/Proxy.list) | [代理](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Proxy.list) | 自己已有的代理策略组 |
| 拒绝 | [Reject.list](rules/Reject.list) | [拒绝](https://raw.githubusercontent.com/suncaomei/Loon/main/rules/Reject.list) | `REJECT` |

每个文件一行写一条匹配条件，策略在订阅时指定。将示例域名换成自己的域名，省略协议和路径。

```text
DOMAIN,api.example.com
DOMAIN-SUFFIX,example.org
```

第一条只匹配 `api.example.com`。第二条匹配 `example.org` 及其所有子域名。尽量避免把同一域名放进多个列表。

## 插件

[拦截测试源码](plugins/RejectDemo.plugin) · [插件订阅链接](https://raw.githubusercontent.com/suncaomei/Loon/main/plugins/RejectDemo.plugin)

复制插件订阅链接，在 Loon 的插件页面添加并启用。插件自带策略，示例只拦截 `www.example.com`。创建新插件时，复制该文件，修改文件名、名称、描述和 `[Rule]` 下的规则。后续需要脚本时，可在仓库根目录新建 `scripts/` 存放 JavaScript 文件。

## 日常更新

修改文件后，在 Sourcetree 中检查差异、暂存、提交并推送，再到 Loon 更新对应订阅。保留文件路径即可沿用原链接。

本机配置和订阅备份放在已忽略的 `private/` 目录。提交前检查规则、插件和脚本里是否含有私人域名、节点密码、Cookie 或令牌。

参考 Loon 官方的[配置示例](https://nsloon.app/docs/Loon/config-example/)和[插件文档](https://nsloon.app/docs/Plugin/)。
