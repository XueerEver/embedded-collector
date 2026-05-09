# API 接口设计

## 1. 通用规范

- **Base URL**：`/api/v1`
- **认证方式**：`Authorization: Bearer <JWT>`
- **响应格式**：

```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

- **分页格式**：

```json
{
  "code": 0,
  "data": {
    "items": [...],
    "total": 150,
    "page": 1,
    "page_size": 20
  }
}
```

- **错误响应**：

```json
{
  "code": 40001,
  "message": "参数校验失败: name 字段不能为空",
  "detail": { "name": ["field required"] }
}
```

- **文档**：Swagger UI `/api/v1/docs`，ReDoc `/api/v1/redoc`

---

## 2. 认证模块 `/api/v1/auth`

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `POST` | `/auth/login` | 管理员登录，返回 JWT | 否 |
| `POST` | `/auth/refresh` | 刷新 Token | 是 |
| `POST` | `/auth/logout` | 登出（Token 加入黑名单） | 是 |
| `GET` | `/auth/me` | 获取当前用户信息 | 是 |

### POST /auth/login

```json
// Request
{ "username": "admin", "password": "xxx" }

// Response
{
  "code": 0,
  "data": {
    "access_token": "eyJ...",
    "refresh_token": "eyJ...",
    "expires_in": 1800
  }
}
```

---

## 3. 厂商模块 `/api/v1/manufacturers`

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `GET` | `/manufacturers` | 厂商列表（分页、搜索、筛选） | 是 |
| `GET` | `/manufacturers/{id}` | 厂商详情 | 是 |
| `POST` | `/manufacturers` | 新增厂商 | 是（管理员） |
| `PUT` | `/manufacturers/{id}` | 更新厂商 | 是（管理员） |
| `DELETE` | `/manufacturers/{id}` | 删除厂商 | 是（管理员） |
| `GET` | `/manufacturers/{id}/products` | 该厂商的产品树 | 是 |
| `GET` | `/manufacturers/{id}/articles` | 该厂商的相关资讯 | 是 |
| `GET` | `/manufacturers/{id}/statistics` | 该厂商的统计信息（产品数、资讯数、资料丰富度分布） | 是 |

### GET /manufacturers 查询参数

```
?search=ST          # 模糊搜索
&category=MCU厂商    # 按类别筛选
&country=China       # 按国别筛选
&page=1&page_size=20
&sort=score_total    # 按评分排序
&order=desc
```

---

## 4. 产品模块 `/api/v1/products`

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `GET` | `/products` | 产品列表 | 是 |
| `GET` | `/products/{id}` | 产品详情（含学习资源关联） | 是 |
| `POST` | `/products` | 新增产品 | 是（管理员） |
| `PUT` | `/products/{id}` | 更新产品 | 是（管理员） |
| `DELETE` | `/products/{id}` | 删除产品 | 是（管理员） |
| `GET` | `/products/{id}/articles` | 该产品的相关资讯 | 是 |
| `GET` | `/products/{id}/learning-resources` | 该产品的学习资源（按路径步骤分组） | 是 |
| `GET` | `/products/compare` | 产品对比（批量查询） | 是 |
| `GET` | `/products/{id}/competitors` | 竞品列表（来自 Neo4j） | 是 |

### GET /products 查询参数

```
?search=STM32F407
&manufacturer_id=xxx
&series=STM32F4
&category=MCU
&status=active
&document_richness_grade=S,A     # 多选：按等级筛选
&page=1&page_size=20
```

### GET /products/compare

```
?ids=uuid1,uuid2,uuid3    # 产品 ID 列表（2-5个）
```

---

## 5. 资讯模块 `/api/v1/articles`

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `GET` | `/articles` | 资讯列表（瀑布流） | 是 |
| `GET` | `/articles/{id}` | 资讯详情 | 是 |
| `POST` | `/articles` | 新增资讯（通常由采集自动创建） | 是（管理员） |
| `PUT` | `/articles/{id}` | 更新资讯（修正摘要、标签等） | 是（管理员） |
| `DELETE` | `/articles/{id}` | 删除资讯 | 是（管理员） |
| `GET` | `/articles/stats` | 资讯统计（按源、按日/周/月） | 是（管理员） |

### GET /articles 查询参数

```
?search=STM32 低功耗
&tags=新品发布,MCU          # 标签多选
&source_type=news,video
&manufacturer_ids=xxx,yyy   # 关联厂商
&product_ids=xxx,yyy        # 关联产品
&sentiment=positive
&language=zh-CN
&published_after=2025-01-01
&published_before=2025-12-31
&sort=published_at          # published_at / like_count / collected_at
&order=desc
&page=1&page_size=20
```

---

## 6. 搜索模块 `/api/v1/search`

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `GET` | `/search` | 综合搜索（返回产品+资讯+视频） | 是 |
| `GET` | `/search/suggest` | 搜索建议（自动补全） | 是 |

### GET /search

```
?q=MCU 车规级 CAN-FD (厂商:ST OR 厂商:NXP)
&type=all           # all / products / articles / videos
&page=1&page_size=20
```

---

## 7. 标签模块 `/api/v1/tags`

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `GET` | `/tags` | 标签列表 | 是 |
| `POST` | `/tags` | 创建标签 | 是（管理员） |
| `PUT` | `/tags/{id}` | 更新标签 | 是（管理员） |
| `DELETE` | `/tags/{id}` | 删除标签 | 是（管理员） |

---

## 8. 采集管理模块 `/api/v1/collector`

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `GET` | `/collector/tasks` | 采集任务列表 | 是（管理员） |
| `POST` | `/collector/tasks` | 创建采集任务 | 是（管理员） |
| `PUT` | `/collector/tasks/{id}` | 更新采集任务 | 是（管理员） |
| `DELETE` | `/collector/tasks/{id}` | 删除采集任务 | 是（管理员） |
| `POST` | `/collector/tasks/{id}/run` | 手动触发采集 | 是（管理员） |
| `POST` | `/collector/tasks/{id}/stop` | 停止采集 | 是（管理员） |
| `POST` | `/collector/tasks/{id}/toggle` | 启用/禁用任务 | 是（管理员） |
| `GET` | `/collector/logs` | 采集日志列表 | 是（管理员） |
| `GET` | `/collector/logs/{id}` | 采集日志详情（含错误堆栈） | 是（管理员） |
| `GET` | `/collector/stats` | 采集成功率统计（按源、按日/周/月） | 是（管理员） |
| `GET` | `/collector/health` | 采集源健康状态 | 是（管理员） |

---

## 9. 评分模块 `/api/v1/scores`

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `GET` | `/scores/config` | 当前评分权重配置 | 是（管理员） |
| `PUT` | `/scores/config` | 更新评分权重配置 | 是（管理员） |
| `POST` | `/scores/calculate` | 手动触发全量评分计算 | 是（管理员） |
| `GET` | `/scores/manufacturer/{id}` | 厂商各维度评分详情 | 是 |
| `GET` | `/scores/product/{id}/richness` | 产品资料丰富度详情 | 是 |

---

## 10. 学习资源模块 `/api/v1/learning-resources`

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `GET` | `/learning-resources` | 学习资源列表 | 是 |
| `GET` | `/learning-resources/{id}` | 学习资源详情 | 是 |
| `POST` | `/learning-resources` | 新增学习资源 | 是（管理员） |
| `PUT` | `/learning-resources/{id}` | 更新学习资源 | 是（管理员） |
| `DELETE` | `/learning-resources/{id}` | 删除学习资源 | 是（管理员） |
| `GET` | `/learning-resources/path-templates` | 学习路径模板列表 | 是 |
| `PUT` | `/learning-resources/path-templates` | 更新学习路径模板 | 是（管理员） |

---

## 11. 通知模块 `/api/v1/notifications` (P1)

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `GET` | `/notifications/subscriptions` | 订阅列表 | 是 |
| `POST` | `/notifications/subscriptions` | 创建订阅规则 | 是 |
| `PUT` | `/notifications/subscriptions/{id}` | 更新订阅规则 | 是 |
| `DELETE` | `/notifications/subscriptions/{id}` | 删除订阅规则 | 是 |
| `POST` | `/notifications/test` | 测试发送通知 | 是（管理员） |

---

## 12. 管理后台模块 `/api/v1/admin`

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| `GET` | `/admin/dashboard` | 系统概览统计 | 是（管理员） |
| `GET` | `/admin/config` | 系统配置 | 是（管理员） |
| `PUT` | `/admin/config` | 更新系统配置 | 是（管理员） |

### GET /admin/dashboard 响应

```json
{
  "code": 0,
  "data": {
    "manufacturers_count": 52,
    "products_count": 10230,
    "articles_count": 45678,
    "learning_resources_count": 3240,
    "articles_today": 520,
    "collection_success_rate": 0.94,
    "active_tasks": 15,
    "failed_tasks": 1
  }
}
```
