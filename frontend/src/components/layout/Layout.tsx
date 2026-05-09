import { Outlet } from "react-router-dom";
import Header from "./Header";
import Sidebar from "./Sidebar";

/** 前台布局：Header + 内容 */
export function MainLayout() {
  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <Header />
      <main className="mx-auto w-full max-w-[1400px] flex-1 p-4 tablet:p-6">
        <Outlet />
      </main>
      <footer className="border-t border-slate-200 bg-white py-4 text-center text-xs text-slate-400">
        嵌入式厂商信息采集与分析平台 &copy; 2025
      </footer>
    </div>
  );
}

/** 后台布局：Header + Sidebar + 内容 */
export function AdminLayout() {
  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <Header />
      <div className="flex flex-1">
        <Sidebar />
        <main className="flex-1 p-4 tablet:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
