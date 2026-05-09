import apiClient from "./client";
import type { LearningResource, ProductLearningPath, LearningPathStep } from "@/types";

/** 学习资源列表 */
export function getLearningResources(params?: {
  product_id?: string;
  platform?: string;
  type?: string;
  learning_path_step?: string;
  page?: number;
  page_size?: number;
}): Promise<{ items: LearningResource[]; total: number; page: number; page_size: number }> {
  return apiClient.get("/learning-resources", { params }).then((r) => r as unknown as ReturnType<typeof getLearningResources>);
}

/** 学习路径步骤定义 */
export function getLearningPathSteps(): Promise<LearningPathStep[]> {
  return apiClient.get("/learning-resources/steps/list").then((r) => r as unknown as LearningPathStep[]);
}

/** 产品学习路径 */
export function getProductLearningPath(productId: string): Promise<ProductLearningPath> {
  return apiClient.get(`/learning-resources/by-product/${productId}`).then((r) => r as unknown as ProductLearningPath);
}
