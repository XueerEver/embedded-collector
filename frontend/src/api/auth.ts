import apiClient from "./client";
import type { LoginRequest, LoginResponse } from "@/types";

/** 管理员登录 */
export function login(data: LoginRequest): Promise<LoginResponse> {
  return apiClient.post("/auth/login", data).then((r) => r as unknown as LoginResponse);
}
