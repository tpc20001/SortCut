#!/bin/sh
# 測試用：慢一點的 ffmpeg；檔名有 hang 的直接卡住
for a in "$@"; do case "$a" in *hang*) exec sleep 600;; esac; done
sleep "${FFSLOW:-1}"
exec ffmpeg "$@"
