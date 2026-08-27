#!/usr/bin/env bash
# 启动 Ontop 学习环境（PostgreSQL + Ontop SPARQL 端点）
set -e
cd "$(dirname "$0")/.."

# 1. 准备 PostgreSQL JDBC 驱动（ontop 容器需要，首次自动下载）
JDBC_DIR="jdbc"
JDBC_JAR="$JDBC_DIR/postgresql.jar"
if [ ! -f "$JDBC_JAR" ]; then
  echo "==> 下载 PostgreSQL JDBC 驱动到 $JDBC_JAR ..."
  mkdir -p "$JDBC_DIR"
  curl -fL --retry 3 -o "$JDBC_JAR" \
    "https://repo1.maven.org/maven2/org/postgresql/postgresql/42.7.4/postgresql-42.7.4.jar" \
    || { echo "驱动下载失败，请手动下载后放到 $JDBC_JAR"; exit 1; }
fi

# 2. 启动容器（首次需拉取镜像，请耐心等待）
echo "==> 启动 Ontop 学习环境（首次启动需拉取镜像）..."
docker compose up -d

# 3. 等待 SPARQL 端点就绪（懒初始化模式，首个查询触发连接）
echo "==> 等待 SPARQL 端点就绪..."
for _ in $(seq 1 60); do
  # RDF4J 不接受裸数字投影（SELECT 1 WHERE {}），用通配投影做健康检查
  if curl -sf "http://localhost:8080/sparql?query=SELECT%20%2A%20WHERE%20%7B%7D" >/dev/null 2>&1; then
    echo "==> 端点就绪！"
    break
  fi
  sleep 2
done

echo ""
echo "======================================================="
echo "  SPARQL 端点 : http://localhost:8080/sparql"
echo "  网页查询界面: http://localhost:8080/"
echo "======================================================="
echo ""
echo "==> 快速验证：查一下有多少人"
./scripts/query.sh queries/01-基础查询.rq 2>/dev/null | head -n 20 || \
  curl -sG "http://localhost:8080/sparql" \
    --data-urlencode 'query=PREFIX : <http://example.org/team#> SELECT ?n WHERE { ?p :name ?n }' \
    -H "Accept: application/sparql-results+json" | python3 -m json.tool | head -n 30