-- ============================================================
-- 00 · 建表与数据（技术团队场景）
--
-- 与 NebulaGraph 学习项目的"技术团队知识图谱"使用同一份业务数据，
-- 便于对比两种建模范式：图数据库(点-边) vs 虚拟知识图谱(关系型+本体+映射)。
--
-- 表结构设计原则：
--   实体表（person / organization / project / skill）：主键即业务 ID
--   关系表（works_at / works_on / has_skill / belongs_to / cooperates_with）：
--   外键引用实体表，多对多关系拆成中间表
-- ============================================================

-- ---------- 实体表 ----------
CREATE TABLE person (
  id   VARCHAR(32) PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  age  INT,
  city VARCHAR(50)
);

CREATE TABLE organization (
  id       VARCHAR(32) PRIMARY KEY,
  name     VARCHAR(100) NOT NULL,
  industry VARCHAR(50)
);

CREATE TABLE project (
  id     VARCHAR(32) PRIMARY KEY,
  name   VARCHAR(100) NOT NULL,
  status VARCHAR(20)
);

CREATE TABLE skill (
  id   VARCHAR(32) PRIMARY KEY,
  name VARCHAR(50) NOT NULL
);

-- ---------- 关系表 ----------
-- 任职：person -> organization（带关系属性：职位、入职年份）
CREATE TABLE works_at (
  person_id       VARCHAR(32) REFERENCES person(id),
  organization_id VARCHAR(32) REFERENCES organization(id),
  position        VARCHAR(50),
  start_year      INT,
  PRIMARY KEY (person_id, organization_id)
);

-- 参与：person -> project（带关系属性：角色）
CREATE TABLE works_on (
  person_id  VARCHAR(32) REFERENCES person(id),
  project_id VARCHAR(32) REFERENCES project(id),
  role       VARCHAR(50),
  PRIMARY KEY (person_id, project_id)
);

-- 技能：person -> skill（带关系属性：熟练度 1-5）
CREATE TABLE has_skill (
  person_id VARCHAR(32) REFERENCES person(id),
  skill_id  VARCHAR(32) REFERENCES skill(id),
  level     INT,
  PRIMARY KEY (person_id, skill_id)
);

-- 归属：project -> organization
CREATE TABLE belongs_to (
  project_id      VARCHAR(32) REFERENCES project(id),
  organization_id VARCHAR(32) REFERENCES organization(id),
  PRIMARY KEY (project_id, organization_id)
);

-- 协作：person <-> person（自引用多对多）
CREATE TABLE cooperates_with (
  person_id_1 VARCHAR(32) REFERENCES person(id),
  person_id_2 VARCHAR(32) REFERENCES person(id),
  since       DATE,
  PRIMARY KEY (person_id_1, person_id_2)
);

-- ---------- 数据 ----------
INSERT INTO organization (id, name, industry) VALUES
  ('org1', 'NebulaTech', 'Database'),
  ('org2', 'GraphSoft',  'Graph Computing'),
  ('org3', 'DataWorks',  'Big Data');

INSERT INTO project (id, name, status) VALUES
  ('proj1', 'NebulaGraph 3.8', 'active'),
  ('proj2', 'Graph Studio',    'active'),
  ('proj3', 'Data Pipeline',   'finished'),
  ('proj4', 'AI 推荐系统',     'active');

INSERT INTO skill (id, name) VALUES
  ('sk1', 'Python'),
  ('sk2', 'Go'),
  ('sk3', 'Java'),
  ('sk4', 'C++'),
  ('sk5', 'SQL'),
  ('sk6', '机器学习');

INSERT INTO person (id, name, age, city) VALUES
  ('p1', 'Alice', 30, '北京'),
  ('p2', 'Bob',   25, '上海'),
  ('p3', 'Carol', 35, '北京'),
  ('p4', 'Dave',  28, '深圳'),
  ('p5', 'Eve',   32, '上海'),
  ('p6', 'Frank', 29, '北京'),
  ('p7', 'Grace', 27, '杭州');

INSERT INTO works_at (person_id, organization_id, position, start_year) VALUES
  ('p1', 'org1', 'Engineer',  2019),
  ('p2', 'org1', 'Engineer',  2020),
  ('p3', 'org2', 'Manager',   2016),
  ('p4', 'org3', 'Analyst',   2021),
  ('p5', 'org2', 'Engineer',  2018),
  ('p6', 'org1', 'Architect', 2017),
  ('p7', 'org3', 'Engineer',  2022),
  ('p2', 'org2', 'Consultant', 2022);

INSERT INTO works_on (person_id, project_id, role) VALUES
  ('p1', 'proj1', '核心开发'),
  ('p2', 'proj1', '测试'),
  ('p6', 'proj1', '架构设计'),
  ('p3', 'proj2', '产品经理'),
  ('p5', 'proj2', '前端开发'),
  ('p4', 'proj3', '数据开发'),
  ('p7', 'proj3', '数据开发'),
  ('p1', 'proj4', '算法工程师'),
  ('p7', 'proj4', '算法工程师');

INSERT INTO has_skill (person_id, skill_id, level) VALUES
  ('p1', 'sk1', 5), ('p1', 'sk6', 4),
  ('p2', 'sk2', 4), ('p2', 'sk5', 3),
  ('p3', 'sk3', 5),
  ('p4', 'sk5', 5), ('p4', 'sk1', 3),
  ('p5', 'sk1', 4), ('p5', 'sk3', 3),
  ('p6', 'sk4', 5), ('p6', 'sk2', 4),
  ('p7', 'sk1', 4), ('p7', 'sk6', 5);

INSERT INTO belongs_to (project_id, organization_id) VALUES
  ('proj1', 'org1'),
  ('proj2', 'org2'),
  ('proj3', 'org3'),
  ('proj4', 'org1');

INSERT INTO cooperates_with (person_id_1, person_id_2, since) VALUES
  ('p1', 'p2', DATE '2020-03-01'),
  ('p1', 'p6', DATE '2019-08-15'),
  ('p2', 'p6', DATE '2020-05-20'),
  ('p3', 'p5', DATE '2018-01-10'),
  ('p4', 'p7', DATE '2022-02-14'),
  ('p5', 'p3', DATE '2018-01-10'),
  ('p6', 'p1', DATE '2019-08-15');