# Ontop 虚拟知识图谱（VKG）从 0 到实战学习项目

> 目标：从零学会用 **Ontop** 做**本体建模**与**虚拟知识图谱**，把关系型数据库
> 变成可查询的 SPARQL 知识图谱（数据不迁移、不复制，天然实时）。
>
> 技术栈：Docker Compose 部署 + PostgreSQL + OWL 2 QL 本体 + OBDA 映射 + SPARQL + Python（SPARQLWrapper）

## 为什么学 Ontop？

传统的知识图谱建设是"搬数据"：ETL 把数据库复制进图数据库或 RDF 仓库，
随之而来的是数据同步、存储翻倍、实时性差。

Ontop 是开源的 **Virtual Knowledge Graph（虚拟知识图谱）系统**，核心思路完全不同：

```
SPARQL 查询
    │ Ontop 依据本体改写(rewriting) + 依据映射展开(unfolding)
    ▼
SQL 查询
    │
    ▼
关系型数据库（数据只在这一份）
```

- **不复制数据**：知识图谱是数据库之上的一层"语义视图"
- **天然实时**：数据库更新，查询立即体现，没有同步任务
- **本体推理**：类继承等语义约束由本体表达，查询时自动扩展（如"经理也是员工"）
- **数据治理简单**：只有一套数据源，一套真相

## 学习路线

| 阶段 | 内容 | 对应文件 |
|------|------|----------|
| 0. 数据准备 | PostgreSQL 建表 + 示例数据（与 NebulaGraph 学习项目同一份业务数据） | [sql/](sql/) |
| 1. 部署 | OBDA 三层架构（数据 / 映射 / 本体）、Docker Compose 启动 | [docs/01-架构与部署.md](docs/01-架构与部署.md) |
| 2. 本体建模 | 类、对象属性、数据属性、继承（Turtle 语法） | [docs/02-本体建模.md](docs/02-本体建模.md) + [ontology/](ontology/) |
| 3. 映射语言 | OBDA 映射：SQL 查询 → RDF 三元组模板 | [docs/03-映射语言.md](docs/03-映射语言.md) + [mappings/](mappings/) |
| 4. SPARQL 查询 | 查询虚拟图谱、理解改写/展开、本体推理 | [docs/04-SPARQL查询.md](docs/04-SPARQL查询.md) + [queries/](queries/) |
| 5. Python 客户端 | SPARQLWrapper 接入端点，查看改写后的 SQL | [docs/05-Python客户端.md](docs/05-Python客户端.md) + [python/](python/) |
| 6. 实战项目 | 项目-成员-组织、同事、交叉技能等业务查询 | [queries/05-实战项目.rq](queries/05-实战项目.rq) + [python/03-实战项目.py](python/03-实战项目.py) |

## 快速开始

```bash
# 1. 启动环境（首次自动下载 JDBC 驱动并拉取镜像，耐心等待）
./scripts/start.sh

# 2. 发一个查询（从文件读 SPARQL）
./scripts/query.sh queries/01-基础查询.rq

# 3. 或在浏览器打开网页查询界面
#    http://localhost:8080/

# 4. 依次运行练习
./scripts/query.sh queries/02-JOIN与过滤.rq
./scripts/query.sh queries/03-聚合与排序.rq
./scripts/query.sh queries/04-本体推理.rq
./scripts/query.sh queries/05-实战项目.rq
```

> **重要**：Ontop 是**懒初始化**（ONTOP_LAZY_INIT=true），启动后首个查询
> 才连接数据库。若首次查询提示慢或报错，稍等片刻重试即可。
> 修改 `.obda` / `.ttl` 后，开发模式会自动重启端点；否则 `docker compose restart ontop`。

连接信息：

| 项 | 值 |
|----|----|
| SPARQL 端点 | http://localhost:8080/sparql |
| 网页界面 | http://localhost:8080/ |
| 数据库（PostgreSQL） | 容器内 `db:5432`，用户 `ontop`，库 `team` |
| 查询测试（curl） | `curl -sG "http://localhost:8080/sparql" --data-urlencode 'query=SELECT 1 WHERE {}'` |

## 目录结构

```
learning-ontop/
├── docker-compose.yml      # PostgreSQL + Ontop 部署（含详细注释）
├── config/                 # Ontop 连接配置（postgres.properties）
├── docs/                   # 学习文档（按阶段组织）
├── sql/                    # 数据库初始化脚本（建表 + 数据）
├── ontology/               # 本体文件（Turtle，递进两个版本）
├── mappings/               # OBDA 映射文件（递进三个版本）
├── queries/                # SPARQL 练习（5 个，可直接 ./scripts/query.sh）
├── python/                 # Python 客户端示例
├── scripts/                # 辅助脚本（启动/停止/查询）
├── data/                   # 数据库数据（自动生成，勿手动修改）
└── jdbc/                   # JDBC 驱动（start.sh 自动下载）
```

## 常用命令速查

```bash
./scripts/start.sh                     # 启动环境
./scripts/stop.sh                      # 停止（保留数据）
./scripts/query.sh queries/01-基础查询.rq   # 执行查询文件
docker compose ps                      # 查看服务状态
docker compose logs -f ontop           # 查看 ontop 日志
# 查看 SPARQL 被改写成的 SQL（开发模式，学习利器）
curl -sG "http://localhost:8080/ontop/reformulate" \
  --data-urlencode 'query=PREFIX : <http://example.org/team#> SELECT ?n WHERE { ?p :name ?n }'
```

## 术语对照（结合你的图数据库项目）

| Ontop / OBDA 术语 | 关系型数据库 | 图数据库（NebulaGraph） | 说明 |
|-------------------|--------------|------------------------|------|
| 类（Class） | 实体表 | Tag（点类型） | 一类实体的抽象 |
| 实例（Individual） | 一行记录 | 点（Vertex） | 具体实体 |
| 对象属性（ObjectProperty） | 关系表/外键 | Edge Type（边类型） | 实体间的关系 |
| 数据属性（DatatypeProperty） | 字段 | 属性（Property） | 字面量属性 |
| subClassOf（继承） | 无 | 多 Tag | 概念层级 → 查询时推理扩展 |
| 本体（Ontology） | 业务规则 | Schema | 语义模型 |
| 映射（Mapping） | 视图 | Schema | 关系模式 → 三元组模板 |
| **VS** | **SQL** | **nGQL** | **SPARQL（自动翻译成 SQL）** |

## 官方资源

- 官网：<https://ontop-vkg.org/>
- GitHub：<https://github.com/ontop/ontop>
- Docker 教程（Endpoint）：<https://ontop-vkg.org/tutorial/endpoint/endpoint-docker.html>
- 映射语言文档：<https://ontop-vkg.org/guide/advanced/mapping-language.html>