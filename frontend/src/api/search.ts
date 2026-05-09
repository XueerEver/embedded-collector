import apiClient from "./client";
import type { Article, Product } from "@/types";

interface SearchResult {
  items: (Article | Product)[];
  total: number;
  page: number;
  page_size: number;
}

/** 全文搜索 */
export function search(params: { keyword: string; source_type?: string; tags?: string; page?: number; page_size?: number }): Promise<SearchResult> {
  return apiClient.get("/search", { params }).then((r) => r as unknown as SearchResult);
}
