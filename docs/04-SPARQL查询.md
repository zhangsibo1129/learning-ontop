# 04 · SPARQL 查询

> 前置：环境已启动（[01-架构与部署.md](01-架构与部署.md)），端点位于
> `http://localhost:8080/sparql`。练习文件在 [queries/](../queries/) 目录。

## 1. 基本查询形式

SPARQL 的核心是**三元组模式**（主语 谓词 宾语），变量以 `?` 开头：

```sparql
PREFIX : <http://example.org/team#>

SELECT ?person ?name WHERE {
  ?person a :Person ;      ; 等价于 ?person rdf:type :Person
          :name ?name .   ; 同一变量继续追加条件
}
```

在 Ontop 中，SPARQL 不是查一张"物理 RDF 表"，而是**在虚拟图谱上查询**：
每个三元组模式都会被映射展开成 SQL（见 [03-映射语言.md](03-映射语言.md)）。

## 2. 与 SQL 的核心差异

| SQL（关系型） | SPARQL（图谱） | 说明 |
|---------------|----------------|------|
| `JOIN ... ON` | 共享同一个变量 | 两个三元组模式用同一变量自动连接 |
| `WHERE col = 值` | `:name "张三"` / `FILTER` | 值约束直接内联 |
| `SELECT a, b FROM t` | `SELECT ?a ?b` | 投影即"把变量放到 SELECT" |
| `GROUP BY` / `COUNT` | `GROUP BY` / `COUNT(?x)` | 聚合语法几乎一致 |
| 表名/列名 | 类/属性（语义概念） | 写查询不用知道数据库长什么样 |

**典型例子**（[queries/02-JOIN与过滤.rq](../queries/02-JOIN与过滤.rq)）：

```sparql
SELECT ?name ?position ?startYear WHERE {
  ?employment :employer ?org ;      ; JOIN：works_at × organization
              :employee ?person ;   ;       × person
              :position ?position ;
              :startYear ?startYear .
  ?org :orgName "NebulaTech" .     ; WHERE 条件
  ?person :name ?name ; :age ?age .
  FILTER(?age > 28)                ; 数值过滤
}
```

> 职位/入职年份是"关系属性"，通过 `:Employment` 关系节点建模
> （不是直接挂在人上），这样"哪个职位属于哪次任职"才精确。
> 关系节点的概念见 [02-本体建模.md](02-本体建模.md)。

## 3. 本体驱动的查询改写（Rewriting）

这是 Ontop 与"给数据库套一层 REST"的本质区别。当本体声明了
`Manager ⊑ Employee ⊑ Person` 时：

```
原始查询: { ?person a :Person . ... }
        ↓ 改写 (Ontop 依据 TBox)
改写后:  { ?person a :Person . ... }      ; Person 直接命中
         UNION { ?person a :Employee . ... }  ; 子类也命中
         UNION { ?person a :Manager . ... }
        ↓ 展开 (依据映射)
SQL:     SELECT ... FROM person
         UNION SELECT ... FROM works_at(Employee 映射的 source)
         UNION SELECT ... FROM works_at WHERE position='Manager'
```

所以 [queries/04-本体推理.rq](../queries/04-本体推理.rq) 查询"员工"，
会命中**只被映射为 :Manager 的 Carol** —— 这就是虚拟推理。

> 想看改写后的真实 SQL？开发模式下访问
> `/ontop/reformulate?query=<URL 编码后的 SPARQL>`，或用
> `./scripts/query.sh` 之外的 `curl` 直接看返回 JSON。
> Python 示例见 [python/03-实战项目.py](../python/03-实战项目.py)。

## 4. 常用查询技巧

### 4.1 可选属性：OPTIONAL

```sparql
SELECT ?name ?city WHERE {
  ?person a :Person ; :name ?name .
  OPTIONAL { ?person :city ?city }   ; 没城市信息时 ?city 为未绑定
}
```

### 4.2 聚合与排序

```sparql
SELECT ?orgName (COUNT(?person) AS ?cnt) WHERE {
  ?person :worksAt ?org . ?org :orgName ?orgName .
}
GROUP BY ?orgName
ORDER BY DESC(?cnt)
```

### 4.3 多跳遍历（关系链）

```sparql
; Alice 所在公司 = ?org，同事 = 在同一 ?org 下任职的其他人
SELECT DISTINCT ?colleagueName WHERE {
  <http://example.org/team#person/p1> :worksAt ?org .
  ?colleague :worksAt ?org ; :name ?colleagueName .
  FILTER(?colleague != <http://example.org/team#person/p1>)
}
```

### 4.4 常量 IRI / 变量 IRI

IRI 可以写常量也可以由变量充当对象（`:worksAt ?org`）。

> **注意**：带 `/` 的具体 IRI（如 `http://example.org/team#person/p1`）不能写成
> 前缀简写 `:person/p1`（会被解析成属性路径），要写完整的尖括号形式
> `<http://example.org/team#person/p1>`。IRI 模板 `:person/{id}` 仅在映射文件里合法。

## 5. 练习（按顺序执行）

```bash
./scripts/query.sh queries/01-基础查询.rq   # 所有人（含推理）
./scripts/query.sh queries/02-JOIN与过滤.rq  # 对象属性 JOIN + FILTER
./scripts/query.sh queries/03-聚合与排序.rq  # 各公司人数
./scripts/query.sh queries/04-本体推理.rq    # 员工（经理也算）
./scripts/query.sh queries/05-实战项目.rq    # 项目-成员-组织 三表连接
```

也可以在浏览器打开 <http://localhost:8080/> 用网页界面执行。

**思考题：**

1. SPARQL 的 JOIN 写法为什么比 SQL 更"自然"？变量复用意味着什么？
2. `FILTER(?age > 28)` 时，如果 age 映射没写 `^^xsd:integer`，会发生什么？
3. 查询 `:Person` 与查询 `:Employee` 的结果差在哪？这反映了本体的什么能力？
4. 什么场景下 SPARQL 查询无法改写（Ontop 会整段透传 SQL）？

## 6. 下一步

掌握查询后，进入 [05-Python客户端.md](05-Python客户端.md) 学习用 Python 接入虚拟知识图谱。