import apiClient from "./client";
import type { PaginatedData, Article, ArticleFilters } from "@/types";

/** 资讯列表 */
export function getArticles(params?: ArticleFilters & { page?: number; page_size?: number }): Promise<PaginatedData<Article>> {
  const queryParams: Record<string, string> = {};
  if (params) {
    if (params.keyword) queryParams.keyword = params.keyword;
    if (params.tags?.length) queryParams.tags = params.tags.join(",");
    if (params.manufacturer_ids?.length) queryParams.manufacturer_ids = params.manufacturer_ids.join(",");
    if (params.source_type) queryParams.source_type = params.source_type;
    if (params.sentiment) queryParams.sentiment = params.sentiment;
    if (params.language) queryParams.language = params.language;
    if (params.published_after) queryParams.published_after = params.published_after;
    if (params.published_before) queryParams.published_before = params.published_before;
    if (params.sort) queryParams.sort = params.sort;
    if (params.order) queryParams.order = params.order;
    if (params.page) queryParams.page = String(params.page);
    if (params.page_size) queryParams.page_size = String(params.page_size);
  }
  return apiClient.get("/articles", { params: queryParams }).then((r) => r as unknown as PaginatedData<Article>);
}

/** 资讯详情 */
export function getArticle(id: string): Promise<Article> {
  return apiClient.get(`/articles/${id}`).then((r) => r as unknown as Article);
}
