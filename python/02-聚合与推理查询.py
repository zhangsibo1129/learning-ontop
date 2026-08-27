"""
02 · 聚合与推理查询
演示：聚合统计、OPTIONAL 可选属性、以及本体驱动的"虚拟推理"。

运行前提：环境已启动（./scripts/start.sh）
运行方式：cd python && python 02-聚合与推理查询.py
"""
from SPARQLWrapper import SPARQLWrapper, JSON

ENDPOINT = "http://localhost:8080/sparql"
PREFIX = "PREFIX : <http://example.org/team#>\n"


def run_query(query):
    sparql = SPARQLWrapper(ENDPOINT)
    sparql.setQuery(PREFIX + query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    return results["results"]["bindings"]


def main():
    # 1. 聚合：每家公司的人数（GROUP BY）
    print("== 1. 每家公司的人数 ==")
    rows = run_query("""
        SELECT ?orgName (COUNT(?person) AS ?cnt) WHERE {
          ?person :worksAt ?org . ?org :orgName ?orgName .
        }
        GROUP BY ?orgName
        ORDER BY DESC(?cnt)
    """)
    for row in rows:
        print(f"  {row['orgName']['value']:<12} {row['cnt']['value']} 人")
    print()

    # 2. 聚合：每个项目的参与人数
    print("== 2. 每个项目的参与人数 ==")
    rows = run_query("""
        SELECT ?projectName (COUNT(?person) AS ?cnt) WHERE {
          ?person :worksOn ?project . ?project :projectName ?projectName .
        }
        GROUP BY ?projectName
        ORDER BY DESC(?cnt)
    """)
    for row in rows:
        print(f"  {row['projectName']['value']:<16} {row['cnt']['value']} 人")
    print()

    # 3. OPTIONAL：所有项目及其所属组织（没有归属则显示 NULL）
    print("== 3. 项目及其所属组织（OPTIONAL） ==")
    rows = run_query("""
        SELECT ?projectName ?orgName WHERE {
          ?project a :Project ; :projectName ?projectName .
          OPTIONAL { ?project :belongsTo ?org . ?org :orgName ?orgName . }
        }
    """)
    for row in rows:
        org = row.get("orgName", {}).get("value", "（无归属）")
        print(f"  {row['projectName']['value']:<16} -> {org}")
    print()

    # 4. 本体推理对比：
    #    a) 直接映射为 :Employee 的人
    #    b) 查询 :Employee —— Carol 只被映射为 :Manager（Manager ⊑ Employee）
    #       她仍然作为"员工"被返回 —— 这是本体驱动的查询改写
    print("== 4. 推理演示：Manager ⊑ Employee ⊑ Person ==")
    rows = run_query("""
        SELECT ?name WHERE { ?person a :Employee ; :name ?name . }
        ORDER BY ?name
    """)
    employees = [row["name"]["value"] for row in rows]
    print(f"  a :Employee     -> {employees}")

    rows = run_query("""
        SELECT ?name WHERE { ?person a :Manager ; :name ?name . }
        ORDER BY ?name
    """)
    managers = [row["name"]["value"] for row in rows]
    print(f"  a :Manager      -> {managers}")
    print("  Carol 只被映射为 Manager，但查询 Employee 时她也被包含。")


if __name__ == "__main__":
    main()