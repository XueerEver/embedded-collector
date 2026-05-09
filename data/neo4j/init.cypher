// 嵌入式厂商信息采集与分析平台 - Neo4j 初始化脚本
// 创建约束和索引

// === 唯一约束 ===
CREATE CONSTRAINT manufacturer_id_unique IF NOT EXISTS
FOR (m:Manufacturer) REQUIRE m.id IS UNIQUE;

CREATE CONSTRAINT product_id_unique IF NOT EXISTS
FOR (p:Product) REQUIRE p.id IS UNIQUE;

CREATE CONSTRAINT technology_name_unique IF NOT EXISTS
FOR (t:Technology) REQUIRE t.name IS UNIQUE;

CREATE CONSTRAINT article_id_unique IF NOT EXISTS
FOR (a:Article) REQUIRE a.id IS UNIQUE;

CREATE CONSTRAINT learning_resource_id_unique IF NOT EXISTS
FOR (lr:LearningResource) REQUIRE lr.id IS UNIQUE;

// === 索引 ===
CREATE INDEX manufacturer_short_name_idx IF NOT EXISTS
FOR (m:Manufacturer) ON (m.short_name);

CREATE INDEX product_name_idx IF NOT EXISTS
FOR (p:Product) ON (p.name);

CREATE INDEX product_series_idx IF NOT EXISTS
FOR (p:Product) ON (p.series);

CREATE INDEX technology_category_idx IF NOT EXISTS
FOR (t:Technology) ON (t.category);

CREATE INDEX article_published_at_idx IF NOT EXISTS
FOR (a:Article) ON (a.published_at);

CREATE INDEX learning_resource_platform_idx IF NOT EXISTS
FOR (lr:LearningResource) ON (lr.platform);

CREATE INDEX learning_resource_path_step_idx IF NOT EXISTS
FOR (lr:LearningResource) ON (lr.learning_path_step);
