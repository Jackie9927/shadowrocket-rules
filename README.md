# 我的 Shadowrocket 规则

## 用 iPhone 生成和导入

1. 用 Safari 登录 GitHub，打开[生成 Shadowrocket 配置](https://github.com/Jackie9927/shadowrocket-rules/actions/workflows/build.yml)，点 **Run workflow**，保留 main，再点 **Run workflow** 确认。
2. 打开本次运行，等到出现绿色对勾，在页面下方的 **Artifacts** 里点 **Shadowrocket** 下载。下载包保留 7 天，过期可重新生成。
3. 在「文件」的下载目录里点 ZIP 解压。备份 Shadowrocket 当前配置，再长按解压出的 `shadowrocket.conf`，选择「分享」→ Shadowrocket。
4. 在 Shadowrocket 的「配置」中选中新文件，首页全局路由选择「配置」。节点单独管理。可用「测试规则」检查 qr.yizhongyun.com 是否命中 DIRECT。

仓库私有，没有订阅地址。修改规则后需要重新运行、下载和导入。工作流文件本身更新时也会运行一次。没有定时任务，发布模板保持停用。

## 在 GitHub 维护规则

打开 [personal.ini](personal.ini)，点击铅笔编辑，保存到 main。修改后手机不会自动同步。

- `[Skip]` 每行一个域名，构建时与上游 skip-proxy 合并。用于解决微信扫码等 HTTP 兼容问题，直连策略另写在 [Rule]。
- `[Rule]` 每行一条，个人规则排在上游规则之前。先写具体例外，再写大范围匹配。保留上游广告过滤和代理规则，未命中时默认直连。不要添加 FINAL。

## 构建说明

- build.py 同步上游 skip-proxy 和 [Rule] 里的规则，保留原顺序和 Apple News 外部列表。上游结构、规则类型、外部列表或规则数发生超出检查范围的变化时，构建会停止。检查失败不会替换上次生成的配置。检查不保证上游每条规则都正确。
- general.ini 与 footer.ini 固定了基础配置，避免上游自动修改 DNS、重写或 MITM。保留 general.ini 的 {{skip}} 占位符。后者保留原来的 Google 中国域名重写和 MITM 主机声明。无需为微信扫码开启 HTTPS 解密。不需要这两段时可将 footer.ini 清空。
- 本地运行 python3 -B build.py 生成 public/shadowrocket.conf，或用 python3 -B build.py /path/to/upstream.conf 从本地快照构建。要回退个人改动，可恢复上一次的 personal.ini 再提交。上游出错时可临时切回手机上已备份的配置。

## 来源与许可

基于 Moshel 和 Johnshall 的 [Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever) 黑名单加广告版，加入个人域名兼容项、优先规则和构建脚本。配置按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享，保留来源、修改说明与许可。
