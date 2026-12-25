# Shadowrocket 个人自用配置

这份配置是我为日常使用整理的，基于 Moshel 和 Johnshall 的 [Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever) 项目，选用其中的[黑名单过滤 + 广告版](https://johnshall.github.io/Shadowrocket-ADBlock-Rules-Forever/sr_top500_banlist_ad.conf)。感谢原作者和维护者。

我在 [personal.ini](personal.ini) 里补充了微信扫码、支付宝、国内银行和滴滴相关域名的跳过代理与直连规则。每次构建时，脚本会把这些设置与上游规则合并，个人规则优先匹配，未命中时默认直连。

## iPhone 导入

复制下方配置地址，备份原配置，在 Shadowrocket 的「配置」页点「＋」，粘贴链接并下载。选中新文件，点击「使用配置」，首页全局路由选「配置」。节点需单独添加。

```text
https://jackie9927.github.io/shadowrocket-rules/shadowrocket.conf
```

[查看配置文件](https://jackie9927.github.io/shadowrocket-rules/shadowrocket.conf) · [查看构建结果](https://github.com/Jackie9927/shadowrocket-rules/actions/workflows/build.yml)

GitHub Actions 在 main 收到提交时重新构建，另计划于每天北京时间 09:17 拉取上游。调度可能延迟。测试和检查通过后才部署到 Pages。发布成功后，在手机上对该远程配置执行「更新配置」即可获取新版，更新会覆盖手机上的本地修改。

## 在 GitHub 维护规则

打开 [personal.ini](personal.ini)，点击铅笔编辑，保存到 main。仓库和配置均公开，请勿提交节点、令牌、密码或其他私密信息。

- `[Skip]` 每行一个域名，构建时与上游 skip-proxy 合并。用于解决微信扫码等 HTTP 兼容问题，直连策略另写在 [Rule]。
- `[Rule]` 每行一条，个人规则排在上游规则之前。先写具体例外，再写大范围匹配。保留上游广告过滤和代理规则，未命中时默认直连。不要添加 FINAL。

## 构建说明

- build.py 同步上游 skip-proxy 和 [Rule] 里的规则，保留原顺序和 Apple News 外部列表。上游结构、规则类型、外部列表或规则数发生超出检查范围的变化时，构建会停止。检查失败不会替换上次生成的配置。检查不保证上游每条规则都正确。
- general.ini 与 footer.ini 固定了基础配置，避免上游自动修改 DNS、重写或 MITM。保留 general.ini 的 {{skip}} 占位符。后者保留原来的 Google 中国域名重写和 MITM 主机声明。无需为微信扫码开启 HTTPS 解密。不需要这两段时可将 footer.ini 清空。
- 本地运行 python3 -B build.py 生成 public/shadowrocket.conf，或用 python3 -B build.py /path/to/upstream.conf 从本地快照构建。要回退个人改动，可恢复上一次的 personal.ini 再提交。上游出错时可临时切回手机上已备份的配置。

## 许可

配置按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享，保留来源、修改说明与许可。
