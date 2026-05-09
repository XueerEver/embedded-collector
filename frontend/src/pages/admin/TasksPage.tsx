import { useState, useEffect } from "react";
import apiClient from "@/api/client";
import { LoadingSpinner, EmptyState, ErrorMessage } from "@/components/common/StatusComponents";

interface Task {
  id: string;
  name: string;
  spider_name: string;
  cron_expression: string | null;
  is_enabled: boolean;
  group_name: string | null;
  last_run_at: string | null;
}

interface TaskLog {
  id: string;
  task_id: string;
  started_at: string;
  finished_at: string | null;
  duration_ms: number | null;
  status: string;
  items_collected: number;
  error_message: string | null;
}

export default function TasksPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [expandedTask, setExpandedTask] = useState<string | null>(null);
  const [logs, setLogs] = useState<TaskLog[]>([]);
  const [logsLoading, setLogsLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    apiClient
      .get("/admin/collection-tasks")
      .then((r: unknown) => setTasks(r as Task[]))
      .catch(() => setError("加载采集任务失败"))
      .finally(() => setLoading(false));
  }, []);

  const loadLogs = (taskId: string) => {
    if (expandedTask === taskId) {
      setExpandedTask(null);
      return;
    }
    setExpandedTask(taskId);
    setLogsLoading(true);
    apiClient
      .get(`/admin/collection-tasks/${taskId}/logs`)
      .then((r: unknown) => setLogs(r as TaskLog[]))
      .catch(() => setError("加载采集日志失败"))
      .finally(() => setLogsLoading(false));
  };

  const statusText = (status: string) => {
    switch (status) {
      case "success": return "成功";
      case "partial": return "部分成功";
      case "failed": return "失败";
      default: return status;
    }
  };

  const statusColor = (status: string) => {
    switch (status) {
      case "success": return "bg-green-100 text-green-700";
      case "partial": return "bg-yellow-100 text-yellow-700";
      case "failed": return "bg-red-100 text-red-700";
      default: return "bg-slate-100 text-slate-500";
    }
  };

  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage message={error} />;

  return (
    <div>
      <h1 className="mb-6 text-xl font-bold text-slate-900">采集任务管理</h1>
      {tasks.length === 0 ? (
        <EmptyState message="暂无采集任务" />
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <table className="w-full text-sm">
            <thead className="border-b bg-slate-50">
              <tr>
                <th className="px-4 py-3 text-left font-medium text-slate-600">任务名称</th>
                <th className="px-4 py-3 text-left font-medium text-slate-600">爬虫名称</th>
                <th className="px-4 py-3 text-left font-medium text-slate-600">分组</th>
                <th className="px-4 py-3 text-left font-medium text-slate-600">Cron 表达式</th>
                <th className="px-4 py-3 text-left font-medium text-slate-600">状态</th>
                <th className="px-4 py-3 text-left font-medium text-slate-600">上次执行</th>
                <th className="px-4 py-3 text-left font-medium text-slate-600">日志</th>
              </tr>
            </thead>
            <tbody>
              {tasks.map((t) => (
                <>
                  <tr key={t.id} className="border-t hover:bg-slate-50">
                    <td className="px-4 py-2.5 font-medium text-slate-700">{t.name}</td>
                    <td className="px-4 py-2.5 text-slate-500 font-mono text-xs">{t.spider_name}</td>
                    <td className="px-4 py-2.5 text-slate-400 text-xs">{t.group_name || "-"}</td>
                    <td className="px-4 py-2.5 text-slate-500 font-mono text-xs">{t.cron_expression || "-"}</td>
                    <td className="px-4 py-2.5">
                      <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${
                        t.is_enabled ? "bg-green-100 text-green-700" : "bg-slate-100 text-slate-500"
                      }`}>
                        {t.is_enabled ? "启用" : "禁用"}
                      </span>
                    </td>
                    <td className="px-4 py-2.5 text-xs text-slate-400">{t.last_run_at || "从未执行"}</td>
                    <td className="px-4 py-2.5">
                      <button
                        onClick={() => loadLogs(t.id)}
                        className="text-xs text-primary-600 hover:underline"
                      >
                        {expandedTask === t.id ? "收起日志" : "查看日志"}
                      </button>
                    </td>
                  </tr>
                  {expandedTask === t.id && (
                    <tr key={`${t.id}-logs`}>
                      <td colSpan={7} className="bg-slate-50 px-4 py-3">
                        {logsLoading ? (
                          <LoadingSpinner />
                        ) : logs.length === 0 ? (
                          <p className="text-xs text-slate-400">暂无执行日志</p>
                        ) : (
                          <div className="overflow-x-auto rounded border border-slate-200 bg-white">
                            <table className="w-full text-xs">
                              <thead className="border-b bg-slate-100">
                                <tr>
                                  <th className="px-3 py-2 text-left text-slate-500">开始时间</th>
                                  <th className="px-3 py-2 text-left text-slate-500">结束时间</th>
                                  <th className="px-3 py-2 text-left text-slate-500">耗时(ms)</th>
                                  <th className="px-3 py-2 text-left text-slate-500">状态</th>
                                  <th className="px-3 py-2 text-left text-slate-500">采集数量</th>
                                  <th className="px-3 py-2 text-left text-slate-500">错误信息</th>
                                </tr>
                              </thead>
                              <tbody>
                                {logs.map((log) => (
                                  <tr key={log.id} className="border-t hover:bg-slate-50">
                                    <td className="px-3 py-1.5 text-slate-600">{log.started_at}</td>
                                    <td className="px-3 py-1.5 text-slate-600">{log.finished_at || "-"}</td>
                                    <td className="px-3 py-1.5 text-slate-600">{log.duration_ms ?? "-"}</td>
                                    <td className="px-3 py-1.5">
                                      <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${statusColor(log.status)}`}>
                                        {statusText(log.status)}
                                      </span>
                                    </td>
                                    <td className="px-3 py-1.5 text-slate-600">{log.items_collected}</td>
                                    <td className="px-3 py-1.5 text-red-500 max-w-xs truncate">{log.error_message || "-"}</td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        )}
                      </td>
                    </tr>
                  )}
                </>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
