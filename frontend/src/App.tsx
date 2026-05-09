import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "@/contexts/AuthContext";
import { MainLayout, AdminLayout } from "@/components/layout/Layout";
import ProtectedRoute from "@/components/layout/ProtectedRoute";
import LoginPage from "@/pages/LoginPage";
import FeedPage from "@/pages/FeedPage";
import SearchPage from "@/pages/SearchPage";
import ManufacturerListPage from "@/pages/ManufacturerListPage";
import ManufacturerDetailPage from "@/pages/ManufacturerDetailPage";
import ProductListPage from "@/pages/ProductListPage";
import ProductDetailPage from "@/pages/ProductDetailPage";
import ComparePage from "@/pages/ComparePage";
import DashboardPage from "@/pages/admin/DashboardPage";
import TasksPage from "@/pages/admin/TasksPage";
import DataPage from "@/pages/admin/DataPage";
import ScoresPage from "@/pages/admin/ScoresPage";
import NotificationPage from "@/pages/admin/NotificationPage";

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* 登录页（无布局） */}
          <Route path="/login" element={<LoginPage />} />

          {/* 前台页面 */}
          <Route element={<MainLayout />}>
            <Route path="/" element={<Navigate to="/feed" replace />} />
            <Route path="/feed" element={<FeedPage />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="/manufacturers" element={<ManufacturerListPage />} />
            <Route path="/manufacturers/:id" element={<ManufacturerDetailPage />} />
            <Route path="/products" element={<ProductListPage />} />
            <Route path="/products/compare" element={<ComparePage />} />
            <Route path="/products/:id" element={<ProductDetailPage />} />
          </Route>

          {/* 后台管理（需登录） */}
          <Route element={<ProtectedRoute />}>
            <Route element={<AdminLayout />}>
              <Route path="/admin">
                <Route index element={<Navigate to="dashboard" replace />} />
                <Route path="dashboard" element={<DashboardPage />} />
                <Route path="tasks" element={<TasksPage />} />
                <Route path="data" element={<DataPage />} />
                <Route path="scores" element={<ScoresPage />} />
                <Route path="notifications" element={<NotificationPage />} />
              </Route>
            </Route>
          </Route>

          <Route path="*" element={<Navigate to="/feed" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
