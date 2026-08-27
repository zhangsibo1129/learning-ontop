# 05 · Python 客户端

> 使用 `SPARQLWrapper` 通过 HTTP 调用 Ontop 的 SPARQL 端点。
> Ontop 是标准 SPARQL 端点，任何支持 SPARQL 协议的客户端/语言都可以接入。

## 1. 安装

```bash
cd python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

依赖：`SPARQLWrapper>=2.0.0`

## 2. 最小示例

```python
from SPARQLWrapper import SPARQLWrapper, JSON

endpoint = "http://localhost:8080/sparql"
sparql = SPARQLWrapper(endpoint)

query = """
PREFIX : <http://example.org/team#>
SELECT ?name ?age WHERE {
  ?p a :Person ; :name ?name ; :age ?age .
}
"""

sparql.setQuery(query)
sparql.setReturnFormat(JSON)
results = sparql.query().convert()

for row in results["results"]["bindings"]:
    print(row["name"]["value"], row["age"]["value"])
```

**SPARQLWrapper 关键 API：**

| API | 说明 |
|-----|------|
| `setQuery(q)` | 设置 SPARQL 查询字符串 |
| `setReturnFormat(JSON)` | 结果格式（JSON / XML / CSV ...） |
| `query().convert()` | 执行并解析为 Python 对象 |

**JSON 结果结构：**

```
results
├── "head": {"vars": ["name", "age"]}         # 变量列表
└── "results": {"bindings": [                  # 结果行
      { "name": {"type": "literal", "value": "Alice"},
        "age":  {"type": "literal", "value": "30"} },
      ...
    ]}
```

## 3. 完整示例

本仓库提供了三个递进示例：

| 文件 | 内容 |
|------|------|
| [python/01-连接与基础查询.py](../python/01-连接与基础查询.py) | 连接、基础查询、表格化输出 |
| [python/02-聚合与推理查询.py](../python/02-聚合与推理查询.py) | 聚合、OPTIONAL、本体推理对比 |
| [python/03-实战项目.py](../python/03-实战项目.py) | 业务查询 + 查看改写后的 SQL（reformulate） |

运行方式：

```bash
cd python
python 01-连接与基础查询.py
```

## 4. 常用技巧

### 4.1 结果绑定取值

bindings 中每个变量是一个 dict，`value` 是数值、`type` 是类型标记
（`uri` / `literal` / `typed-literal`）。取数字时记得转类型：

```python
age = int(row["age"]["value"])
```

### 4.2 参数化（防注入 + 可读性）

手动拼接字符串容易出错，直接把值格式化进查询字符串即可
（Ontop 只读、无写入风险，重点是保持 IRI/字面量语法正确）：

```python
name = "Alice"
query = f"""
PREFIX : <http://example.org/team#>
SELECT ?age WHERE {{ :name_filter {name} . }}
"""  # 生产环境用 rdflib 的 paraphrase 或占位符更稳妥
```

### 4.3 查看 Ontop 生成的 SQL（reformulate）

开发模式下（ONTOP_DEV_MODE=true）可调用 `/ontop/reformulate` 看 SPARQL 被翻译成了什么 SQL，
对理解改写/展开机制非常有帮助，示例见 03-实战项目.py：

```python
import urllib.request, urllib.parse

url = "http://localhost:8080/ontop/reformulate"
params = urllib.parse.urlencode({"query": query})
with urllib.request.urlopen(f"{url}?{params}") as resp:
    print(resp.read().decode())   # 返回改写后的 SQL（部分版本为 JSON {"sqlQuery": ...}）
```

### 4.4 结果导出 DataFrame

```bash
pip install sparql-dataframe pandas
```

```python
import sparql_dataframe
df = sparql_dataframe.get("http://localhost:8080/sparql", query)
```

## 5. 常见问题

| 问题 | 解决 |
|------|------|
| 连接失败 / timeout | 确认 `docker compose ps` 中 ontop 为 running；端点地址拼写正确 |
| `EndpointInternalError` | 多为 SQL/映射问题，用 `/ontop/reformulate` 看生成的 SQL 定位 |
| 中文乱码 | 文件使用 UTF-8；SPARQL 查询与数据都按 UTF-8 传输，无需额外设置 |
| 返回的 age 是字符串 | JSON 中字面量都是字符串，需要 `int()` 转换 |
| 浏览器网页端查不到数据 | 确认浏览器能访问 <http://localhost:8080/>，且映射已正确加载 |

## 6. 下一步

- 回顾整个学习闭环：数据（SQL）→ 本体（TTL）→ 映射（OBDA）→ 查询（SPARQL）→ 应用（Python）。
- 进阶方向：`ontop materialize` 把虚拟图谱物化为 RDF；多数据库联邦（lenses）；R2RML 语法对比。