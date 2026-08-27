#!/usr/bin/env bash
# 向 Ontop SPARQL 端点发起查询
#
# 用法：
#   ./scripts/query.sh queries/01-基础查询.rq   # 从文件读取查询
#   ./scripts/query.sh "SELECT 1 WHERE {}"       # 或直接传查询字符串
set -e
cd "$(dirname "$0")/.."

ENDPOINT="http://localhost:8080/sparql"

if [ -z "$1" ]; then
  echo "用法: ./scripts/query.sh <查询文件.rq | 查询字符串>" >&2
  exit 1
fi

if [ -f "$1" ]; then
  curl -sG "$ENDPOINT" --data-urlencode "query@$1" \
    -H "Accept: application/sparql-results+json" | python3 -m json.tool
else
  curl -sG "$ENDPOINT" --data-urlencode "query=$1" \
    -H "Accept: application/sparql-results+json" | python3 -m json.tool
fi