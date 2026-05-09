import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";

export default function Header() {
  const { isAuthenticated, user, logout, isAdmin } = useAuth();
  const navigate = useNavigate();

  return (
    <header className="sticky top-0 z-50 border-b border-slate-200 bg-white shadow-sm">
      <div className="mx-auto flex h-14 max-w-[1400px] items-center justify-between px-4">
        {/* Logo */}
        <Link to="/" className="flex items-center gap-2 text-lg font-bold text-slate-900">
          <span className="text-primary-600 text-xl">&lt;/&gt;</span>
          <span className="hidden tablet:inline">嵌入式厂商情报平台</span>
          <span className="tablet:hidden">情报平台</span>
        </Link>

        {/* 导航链接 */}
        <nav className="flex items-center gap-1 text-sm">
          <Link to="/feed" className="rounded-md px-3 py-1.5 text-slate-600 hover:bg-slate-100 hover:text-slate-900">
            信息流
          </Link>
          <Link to="/search" className="rounded-md px-3 py-1.5 text-slate-600 hover:bg-slate-100 hover:text-slate-900">
            搜索
          </Link>
          <Link to="/manufacturers" className="rounded-md px-3 py-1.5 text-slate-600 hover:bg-slate-100 hover:text-slate-900">
            厂商
          </Link>
          <Link to="/products" className="rounded-md px-3 py-1.5 text-slate-600 hover:bg-slate-100 hover:text-slate-900">
            产品
          </Link>
          <Link to="/products/compare" className="rounded-md px-3 py-1.5 text-slate-600 hover:bg-slate-100 hover:text-slate-900">
            对比
          </Link>
        </nav>

        {/* 用户区域 */}
        <div className="flex items-center gap-3">
          {isAuthenticated ? (
            <>
              {isAdmin && (
                <Link
                  to="/admin/dashboard"
                  className="rounded-md bg-primary-50 px-3 py-1 text-xs font-medium text-primary-700 hover:bg-primary-100"
                >
                  后台管理
                </Link>
              )}
              <span className="hidden text-sm text-slate-500 tablet:inline">{user?.username}</span>
              <button
                onClick={() => { logout(); navigate("/login"); }}
                className="rounded-md px-3 py-1 text-xs text-slate-500 hover:bg-slate-100 hover:text-slate-700"
              >
                登出
              </button>
            </>
          ) : (
            <button
              onClick={() => navigate("/login")}
              className="rounded-md bg-primary-600 px-4 py-1.5 text-sm font-medium text-white hover:bg-primary-700"
            >
              登录
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
