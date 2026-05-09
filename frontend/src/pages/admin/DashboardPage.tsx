import { useState, useEffect } from "react";
import apiClient from "@/api/client";
import { LoadingSpinner, ErrorMessage } from "@/components/common/StatusComponents";

interface DashboardStats {
  manufacturers_count: number;
  products_count: number;
  articles_count: number;
  articles_today: number;
  tags_count: number;
}

interface HealthSummary {
  total_tasks: number;
  active_tasks: number;
  healthy_tasks: number;
  warning_tasks: number;
  critical_tasks: number;
  overall_success_rate: number | null;
  tasks: {
    task_id: string;
    task_name: string;
    total_runs: number;
    success_rate: number | null;
    consecutive_failures: number;
    status: string;
  }[];
}

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [health, setHealth] = useState<HealthSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    Promise.all([
      apiClient.get("/admin/stats"),
      apiClient.get("/admin/collection-health?lookback_hours=72"),
    ])
      .then(([statsR, healthR]) => {
        setStats(statsR as unknown as DashboardStats);
        setHealth(healthR as unknown as HealthSummary);
      })
      .catch(() => setError("加载统计数据失败"))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage message={error} />;

  const cards = [
    { label: "厂商数量", value: stats?.manufacturers_count ?? "-", color: "bg-blue-500" },
    { label: "产品数量", value: stats?.products_count ?? "-", color: "bg-green-500" },
    { label: "资讯总量", value: stats?.articles_count ?? "-", color: "bg-purple-500" },
    { label: "今日新增资讯", value: stats?.articles_today ?? "-", color: "bg-orange-500" },
  ];

  const statusLabel = (s: string) => {
    switch (s) {
      case "healthy": return "健康";
      case "degraded": return "降级";
      case "warning": return "告警";
      case "critical": return "严重";
      case "no_data": return "无数据";
      default: return s;
    }
  };

  const statusColor = (s: string) => {
    switch (s) {
      case "healthy": return "bg-green-100 text-green-700";
      case "degraded": return "bg-yellow-100 text-yellow-700";
      case "warning": return "bg-orange-100 text-orange-700";
      case "critical": return "bg-red-100 text-red-700";
      default: return "bg-slate-100 text-slate-500";
    }
  };

  return (
    <div>
      <h1 className="mb-6 text-xl font-bold text-slate-900">系统概览</h1>
      <div className="grid gap-4 mobile:grid-cols-2 desktop:grid-cols-4">
        {cards.map((c) => (
          <div key={c.label} className="rounded-xl border border-slate-200 bg-white p-5">
            <div className={`mb-2 h-1 w-10 rounded-full ${c.color}`} />
            <p className="text-2xl font-bold text-slate-900">{c.value}</p>
            <p className="mt-1 text-xs text-slate-500">{c.label}</p>
          </div>
        ))}
      </div>

      {/* 采集健康状态 */}
      {health && (
        <div className="mt-6 rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="mb-4 text-sm font-semibold text-slate-700">
            采集健康状态
            {health.overall_success_rate != null && (
              <span className="ml-2 text-xs font-normal text-slate-400">
                近 72h 成功率 {health.overall_success_rate}%
              </span>
            )}
          </h2>

          {/* 汇总卡片 */}
          <div className="mb-4 grid grid-cols-3 gap-3 text-center">
            <div className="rounded-lg bg-green-50 p-3">
              <p className="text-lg font-bold text-green-700">{health.healthy_tasks}</p>
              <p className="text-[10px] text-green-500">健康</p>
            </div>
            <div className="rounded-lg bg-yellow-50 p-3">
              <p className="text-lg font-bold text-yellow-700">{health.warning_tasks}</p>
              <p className="text-[10px] text-yellow-500">告警</p>
            </div>
            <div className="rounded-lg bg-red-50 p-3">
              <p className="text-lg font-bold text-red-700">{health.critical_tasks}</p>
              <p className="text-[10px] text-red-500">严重</p>
            </div>
          </div>

          {/* 任务明细 */}
          <div className="overflow-x-auto rounded-lg border border-slate-100">
            <table className="w-full text-xs">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-3 py-2 text-left text-slate-500">任务</th>
                  <th className="px-3 py-2 text-left text-slate-500">状态</th>
                  <th className="px-3 py-2 text-right text-slate-500">执行次数</th>
                  <th className="px-3 py-2 text-right text-slate-500">成功率</th>
                  <th className="px-3 py-2 text-right text-slate-500">连续失败</th>
                </tr>
              </thead>
              <tbody>
                {health.tasks.map((t) => (
                  <tr key={t.task_id} className="border-t hover:bg-slate-50">
                    <td className="px-3 py-2 font-medium text-slate-700">{t.task_name}</td>
                    <td className="px-3 py-2">
                      <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-[10px] font-medium ${statusColor(t.status)}`}>
                        {statusLabel(t.status)}
                      </span>
                    </td>
                    <td className="px-3 py-2 text-right text-slate-600">{t.total_runs}</td>
                    <td className="px-3 py-2 text-right text-slate-600">{t.success_rate != null ? `${t.success_rate}%` : "-"}</td>
                    <td className="px-3 py-2 text-right">
                      <span className={t.consecutive_failures >= 3 ? "text-red-600 font-bold" : "text-slate-600"}>
                        {t.consecutive_failures}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 快捷入口 */}
      <div className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="mb-3 text-sm font-semibold text-slate-700">快捷入口</h2>
        <div className="flex flex-wrap gap-3 text-sm">
          <a href="/api/v1/docs" target="_blank" rel="noopener noreferrer" className="rounded-lg border border-primary-200 bg-primary-50 px-4 py-2 text-primary-700 hover:bg-primary-100">
            API 文档 →
          </a>
          <a href="http://localhost:9001" target="_blank" rel="noopener noreferrer" className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-slate-600 hover:bg-slate-50">
            MinIO 控制台 →
          </a>
          <a href="http://localhost:9200" target="_blank" rel="noopener noreferrer" className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-slate-600 hover:bg-slate-50">
            Elasticsearch →
          </a>
        </div>
      </div>
    </div>
  );
}
