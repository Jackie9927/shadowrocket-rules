#!/bin/zsh
set -eu
cd "${0:A:h}"
echo "正在下载上游规则，合并 personal.ini 并检查配置…"
if ! /usr/bin/python3 -B build.py; then
  echo "更新失败。请检查网络及 personal.ini。上次成功的配置保留在 public 目录。"
  exit 1
fi
echo "更新完成。把选中的 shadowrocket.conf 隔空投送到 iPhone，导入 Shadowrocket。"
/usr/bin/open -R "$PWD/public/shadowrocket.conf"
