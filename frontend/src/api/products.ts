import apiClient from "./client";
import type { PaginatedData, Product, ProductFilters } from "@/types";

/** 产品列表 */
export function getProducts(params?: ProductFilters & { page?: number; page_size?: number }): Promise<PaginatedData<Product>> {
  return apiClient.get("/products", { params }).then((r) => r as unknown as PaginatedData<Product>);
}

/** 产品详情 */
export function getProduct(id: string): Promise<Product> {
  return apiClient.get(`/products/${id}`).then((r) => r as unknown as Product);
}

/** 产品对比 */
export function compareProducts(ids: string[]): Promise<Product[]> {
  return apiClient.get("/products/compare", { params: { ids: ids.join(",") } }).then((r) => r as unknown as Product[]);
}
