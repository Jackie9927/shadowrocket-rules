# 我的 Shadowrocket 规则

这个私有仓库只保存项目。没有启用定时构建或订阅发布。templates/publish.yml.disabled 仅作备份，GitHub Actions 不会执行它。

## 在 GitHub 维护规则

打开 [personal.ini](personal.ini)，点击铅笔编辑，保存到 main。修改后手机不会自动同步。

- `[Skip]` 每行一个域名，构建时与上游 skip-proxy 合并。用于解决微信扫码等 HTTP 兼容问题，直连策略另写在 [Rule]。
- `[Rule]` 每行一条，个人规则排在上游规则之前。先写具体例外，再写大范围匹配。保留上游广告过滤和代理规则，未命中时默认直连。不要添加 FINAL。
- 需要更新手机时，点击 Code → Download ZIP，在 Mac 上解压后按下方步骤操作。

## 在 Mac 上使用

1. 打开解压后的目录，确认 personal.ini 已包含最新改动。
2. 双击「更新配置.command」。它会下载上游、合并规则、打开 Finder 并选中 public/shadowrocket.conf。不会发布文件，也不会改变本机代理。
3. 用隔空投送将生成的 shadowrocket.conf 传到 iPhone。在 Shadowrocket 中备份原配置，导入新文件并勾选，首页全局路由选择「配置」。可在配置 → 测试规则中输入 qr.yizhongyun.com，预期策略为 DIRECT，再用微信实测。
4. 这是本地文件方式。每次更新后需要重新导入手机。若 macOS 不允许打开命令文件，在本项目目录运行 /usr/bin/python3 -B build.py 即可。离线测试运行 /usr/bin/python3 -B -m unittest -v。

## 构建说明

- build.py 同步上游 skip-proxy 和 [Rule] 里的规则，保留原顺序和 Apple News 外部列表。上游结构、规则类型、外部列表或规则数发生超出检查范围的变化时，构建会停止。检查失败不会替换上次生成的配置。检查不保证上游每条规则都正确。
- general.ini 与 footer.ini 固定了基础配置，避免上游自动修改 DNS、重写或 MITM。保留 general.ini 的 {{skip}} 占位符。后者保留原来的 Google 中国域名重写和 MITM 主机声明。无需为微信扫码开启 HTTPS 解密。不需要这两段时可将 footer.ini 清空。
- 本地运行 python3 -B build.py 生成 public/shadowrocket.conf，或用 python3 -B build.py /path/to/upstream.conf 从本地快照构建。要回退个人改动，可恢复上一次的 personal.ini 再提交。上游出错时可临时切回手机上已备份的配置。

## 来源与许可

基于 Moshel 和 Johnshall 的 [Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever) 黑名单加广告版，加入个人域名兼容项、优先规则和构建脚本。配置按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享，保留来源、修改说明与许可。
