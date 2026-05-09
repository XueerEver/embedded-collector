import apiClient from "./client";
import type { PaginatedData, Manufacturer } from "@/types";

/** 厂商列表 */
export function getManufacturers(params?: {
  page?: number;
  page_size?: number;
  category?: string;
  keyword?: string;
}): Promise<PaginatedData<Manufacturer>> {
  return apiClient.get("/manufacturers", { params }).then((r) => r as unknown as PaginatedData<Manufacturer>);
}

/** 厂商详情 */
export function getManufacturer(id: string): Promise<Manufacturer> {
  return apiClient.get(`/manufacturers/${id}`).then((r) => r as unknown as Manufacturer);
}
