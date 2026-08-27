"""
03 · 实战项目
技术团队知识图谱的端到端案例：
  1. 项目-成员-组织 三表连接的业务查询（SQL 里要写 4 次 JOIN）
  2. 同事与"同事的同事"（图遍历风格查询）
  3. 交叉技能筛选：同时掌握 Python 和机器学习的人
  4. 观看 Ontop 把 SPARQL 改写成什么 SQL（reformulate，开发模式）

运行前提：环境已启动（./scripts/start.sh）
运行方式：cd python && python 03-实战项目.py
"""
import json
import urllib.parse
import urllib.request

from SPARQLWrapper import SPARQLWrapper, JSON

ENDPOINT = "http://localhost:8080/sparql"
REFORMULATE = "http://localhost:8080/ontop/reformulate"
PREFIX = "PREFIX : <http://example.org/team#>\n"


def run_query(query):
    sparql = SPARQLWrapper(ENDPOINT)
    sparql.setQuery(PREFIX + query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    return results["results"]["bindings"]


def show_reformulated_sql(query, label):
    """在开发模式下查看 SPARQL 被改写成的 SQL"""
    print(f"\n  [Ontop 生成的 SQL] {label}")
    params = urllib.parse.urlencode({"query": PREFIX + query})
    try:
        with urllib.request.urlopen(f"{REFORMULATE}?{params}") as resp:
            raw = resp.read().decode("utf-8", "replace")
            # 兼容两种返回：JSON（{"sqlQuery": ...}）或纯文本改写计划
            try:
                payload = json.loads(raw)
                raw = payload.get("sqlQuery", raw)
            except ValueError:
                pass
            print("  " + raw.replace("\n", "\n  "))
    except Exception as exc:
        print(f"  （reformulate 不可用，请确认 ONTOP_DEV_MODE=true）: {exc}")


def main():
    # 1. 项目-成员-组织：经由关系节点 :Assignment（角色与项目精确绑定）
    print("== 1. 每个项目的成员、角色与所属组织（关系节点） ==")
    q1 = """
        SELECT ?personName ?role ?projectName ?orgName WHERE {
          ?assignment :assignedPerson ?person ;
                      :assignedProject ?project ;
                      :role ?role .
          ?person :name ?personName .
          ?project :projectName ?projectName ; :belongsTo ?org .
          ?org :orgName ?orgName .
        }
        ORDER BY ?projectName
    """
    rows = run_query(q1)
    for row in rows:
        print(f"  {row['personName']['value']:<6} 担任{row['role']['value']:<6} "
              f"参与 {row['projectName']['value']:<14} 归属 {row['orgName']['value']}")
    show_reformulated_sql(q1, "三表连接查询")

    # 2. Alice 的同事（同公司其他员工）
    print("\n== 2. Alice 的同事 ==")
    alice = "<http://example.org/team#person/p1>"
    q2 = f"""
        SELECT DISTINCT ?colleagueName WHERE {{
          {alice} :worksAt ?org .
          ?colleague :worksAt ?org ; :name ?colleagueName .
          FILTER(?colleague != {alice})
        }}
        ORDER BY ?colleagueName
    """
    rows = run_query(q2)
    print("  " + ", ".join(row["colleagueName"]["value"] for row in rows))

    # 3. 同时掌握 Python 和机器学习的人
    print("\n== 3. 同时掌握 Python 和机器学习的人 ==")
    q3 = """
        SELECT ?name WHERE {
          ?person :hasSkill ?s1 ; :hasSkill ?s2 ; :name ?name .
          ?s1 :skillName "Python" .
          ?s2 :skillName "机器学习" .
        }
        ORDER BY ?name
    """
    rows = run_query(q3)
    print("  " + ", ".join(row["name"]["value"] for row in rows))
    show_reformulated_sql(q3, "交叉技能筛选")


if __name__ == "__main__":
    main()