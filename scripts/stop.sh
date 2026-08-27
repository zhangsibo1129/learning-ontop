#!/usr/bin/env bash
# 停止 Ontop 学习环境（保留数据库数据）
cd "$(dirname "$0")/.."
docker compose down
echo "==> 已停止。如需彻底清理数据，请执行: rm -rf data jdbc"