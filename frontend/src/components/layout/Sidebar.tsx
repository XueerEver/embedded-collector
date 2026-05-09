import { NavLink } from "react-router-dom";

const adminLinks = [
  { to: "/admin/dashboard", label: "系统概览" },
  { to: "/admin/tasks", label: "采集任务" },
  { to: "/admin/data", label: "数据管理" },
  { to: "/admin/scores", label: "评分权重" },
  { to: "/admin/notifications", label: "通知设置" },
];

export default function Sidebar() {
  return (
    <aside className="w-48 shrink-0 border-r border-slate-200 bg-white mobile:hidden tablet:block">
      <nav className="sticky top-14 space-y-0.5 p-3">
        <p className="mb-3 px-2 text-xs font-semibold uppercase tracking-wider text-slate-400">
          后台管理
        </p>
        {adminLinks.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            className={({ isActive }) =>
              `block rounded-md px-3 py-2 text-sm transition-colors ${
                isActive
                  ? "bg-primary-50 text-primary-700 font-medium"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
              }`
            }
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
