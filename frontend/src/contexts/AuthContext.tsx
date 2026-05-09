import { createContext, useContext, useState, useCallback, type ReactNode } from "react";
import { login as loginApi } from "@/api/auth";
import type { LoginRequest, LoginResponse, UserInfo } from "@/types";

interface AuthState {
  isAuthenticated: boolean;
  user: UserInfo | null;
  accessToken: string | null;
}

interface AuthContextType extends AuthState {
  login: (data: LoginRequest) => Promise<boolean>;
  logout: () => void;
  isAdmin: boolean;
}

const AuthContext = createContext<AuthContextType | null>(null);

function loadAuthState(): AuthState {
  const token = localStorage.getItem("access_token");
  const username = localStorage.getItem("username");
  const role = localStorage.getItem("role");
  if (token && username && role) {
    return { isAuthenticated: true, user: { username, role }, accessToken: token };
  }
  return { isAuthenticated: false, user: null, accessToken: null };
}

function saveAuthState(token: string, username: string, role: string) {
  localStorage.setItem("access_token", token);
  localStorage.setItem("username", username);
  localStorage.setItem("role", role);
}

function clearAuthState() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("username");
  localStorage.removeItem("role");
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>(loadAuthState);

  const login = useCallback(async (data: LoginRequest): Promise<boolean> => {
    try {
      const res = await loginApi(data) as unknown as LoginResponse;
      saveAuthState(res.access_token, res.username, res.role);
      setState({ isAuthenticated: true, user: { username: res.username, role: res.role }, accessToken: res.access_token });
      return true;
    } catch {
      return false;
    }
  }, []);

  const logout = useCallback(() => {
    clearAuthState();
    setState({ isAuthenticated: false, user: null, accessToken: null });
  }, []);

  return (
    <AuthContext.Provider value={{ ...state, login, logout, isAdmin: state.user?.role === "admin" }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextType {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth 必须在 AuthProvider 内使用");
  return ctx;
}
