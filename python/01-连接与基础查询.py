"""
01 · 连接与基础查询
演示：用 SPARQLWrapper 连接 Ontop SPARQL 端点，执行基础查询并格式化输出。

运行前提：环境已启动（./scripts/start.sh）
运行方式：cd python && python 01-连接与基础查询.py
"""
from SPARQLWrapper import SPARQLWrapper, JSON

ENDPOINT = "http://localhost:8080/sparql"
PREFIX = "PREFIX : <http://example.org/team#>\n"


def run_query(query):
    """执行 SPARQL 查询，返回 bindings 列表（每行一个 dict）"""
    sparql = SPARQLWrapper(ENDPOINT)
    sparql.setQuery(PREFIX + query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    return results["results"]["bindings"]


def print_rows(bindings, columns):
    """把查询结果按表格打印"""
    header = "  ".join(columns)
    print(header)
    print("-" * len(header))
    for row in bindings:
        values = [row.get(col, {}).get("value", "NULL") for col in columns]
        print("  ".join(values))
    print(f"（共 {len(bindings)} 行）\n")


def main():
    # 1. 所有人（a = rdf:type）
    print("== 1. 所有人 ==")
    rows = run_query("""
        SELECT ?person ?name ?age WHERE {
          ?person a :Person ; :name ?name ; :age ?age .
        }
        ORDER BY ?name
    """)
    print_rows(rows, ["person", "name", "age"])

    # 2. 所有组织
    print("== 2. 所有组织 ==")
    rows = run_query("""
        SELECT ?org ?orgName ?industry WHERE {
          ?org a :Organization ; :orgName ?orgName ; :industry ?industry .
        }
    """)
    print_rows(rows, ["org", "orgName", "industry"])

    # 3. 按属性过滤：年龄大于 28 的人（注意 age 需要是数值类型）
    print("== 3. 年龄 > 28 的人 ==")
    rows = run_query("""
        SELECT ?name ?age WHERE {
          ?person a :Person ; :name ?name ; :age ?age .
          FILTER(?age > 28)
        }
        ORDER BY DESC(?age)
    """)
    print_rows(rows, ["name", "age"])

    # 4. 关系节点 JOIN：谁在 GraphSoft 工作、什么职位
    #    职位/入职年份是关系属性，建模在 :Employment 关系节点上
    print("== 4. GraphSoft 的员工 ==")
    rows = run_query("""
        SELECT ?name ?position ?startYear WHERE {
          ?employment :employer ?org ;
                      :employee ?person ;
                      :position ?position ;
                      :startYear ?startYear .
          ?org :orgName "GraphSoft" .
          ?person :name ?name .
        }
        ORDER BY ?startYear
    """)
    print_rows(rows, ["name", "position", "startYear"])


if __name__ == "__main__":
    main()