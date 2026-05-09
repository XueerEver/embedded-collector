/** API 通用响应包裹 */
export interface ApiResponse<T> {
  code: number;
  message: string;
  data: T;
}

/** 分页响应 */
export interface PaginatedData<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

/** 厂商 */
export interface Manufacturer {
  id: string;
  name: string;
  name_en?: string;
  short_name?: string;
  logo_url?: string;
  country?: string;
  website?: string;
  stock_code?: string;
  founded_year?: number;
  description?: string;
  category: string;
  tags: string[];
  swot?: Record<string, string>;
  score_tech?: number;
  score_ecosystem?: number;
  score_supply?: number;
  score_market?: number;
  score_total?: number;
  created_at: string;
  updated_at: string;
}

/** 产品 */
export interface Product {
  id: string;
  manufacturer_id: string;
  name: string;
  series?: string;
  category: string;
  status: "active" | "eol" | "preview";
  description?: string;
  specs?: Record<string, unknown>;
  datasheet_url?: string;
  reference_manual_url?: string;
  document_richness_score?: number;
  document_richness_grade?: "S" | "A" | "B" | "C" | "D";
  document_richness_detail?: Record<string, number>;
  created_at: string;
  updated_at: string;
}

/** 资讯 */
export interface Article {
  id: string;
  title: string;
  summary?: string;
  content_snippet?: string;
  url: string;
  source: string;
  source_type: "news" | "video" | "tutorial" | "blog" | "github";
  author?: string;
  published_at?: string;
  tags: string[];
  sentiment?: "positive" | "negative" | "neutral";
  entities?: {
    manufacturers?: string[];
    products?: string[];
    technologies?: string[];
  };
  like_count: number;
  comment_count: number;
  language?: string;
  collected_at: string;
  created_at: string;
  updated_at: string;
}

/** 标签 */
export interface Tag {
  id: string;
  name: string;
  category?: string;
  description?: string;
}

/** 登录请求 */
export interface LoginRequest {
  username: string;
  password: string;
}

/** 登录响应 */
export interface LoginResponse {
  access_token: string;
  token_type: "bearer";
  username: string;
  role: string;
}

/** 筛选条件 */
export interface ArticleFilters {
  keyword?: string;
  tags?: string[];
  manufacturer_ids?: string[];
  source_type?: string;
  sentiment?: string;
  language?: string;
  published_after?: string;
  published_before?: string;
  sort?: "published_at" | "like_count" | "collected_at";
  order?: "asc" | "desc";
}

/** 产品筛选 */
export interface ProductFilters {
  keyword?: string;
  manufacturer_id?: string;
  category?: string;
  status?: string;
  grade?: string;
}

/** 搜索参数 */
export interface SearchParams {
  keyword: string;
  source_type?: string;
  tags?: string;
  page?: number;
  page_size?: number;
}

/** 用户信息 */
export interface UserInfo {
  username: string;
  role: string;
}

/** 学习资源 */
export interface LearningResource {
  id: string;
  product_id?: string;
  title: string;
  url: string;
  platform?: "B站" | "YouTube" | "CSDN" | "知乎" | "官网";
  type?: "video" | "article" | "document";
  duration_seconds?: number;
  author?: string;
  metadata?: {
    play_count?: number;
    like_count?: number;
    quality_score?: number;
    cover_url?: string;
  };
  summary?: string;
  tags: string[];
  learning_path_step?: string;
  created_at: string;
  updated_at: string;
}

/** 学习路径步骤 */
export interface LearningPathStep {
  step: string;
  label: string;
  order: number;
  description: string;
}

/** 学习路径分组 */
export interface LearningPathGroup {
  step: LearningPathStep;
  resources: LearningResource[];
}

/** 产品学习路径 */
export interface ProductLearningPath {
  product_id: string;
  product_name: string;
  groups: LearningPathGroup[];
}
