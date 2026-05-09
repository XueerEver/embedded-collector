import apiClient from "./client";
import type { Tag } from "@/types";

/** 标签列表 */
export function getTags(): Promise<Tag[]> {
  return apiClient.get("/tags").then((r) => r as unknown as Tag[]).catch(() => []);
}
