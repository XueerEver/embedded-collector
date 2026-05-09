import { useState, useEffect } from "react";
import apiClient from "@/api/client";
import { LoadingSpinner, ErrorMessage } from "@/components/common/StatusComponents";

interface NotifyConfig {
  email: {
    enabled: boolean;
    smtp_host: string;
    smtp_port: number;
    smtp_user: string;
    smtp_password: string;
    from_addr: string;
    to_addrs: string;
  };
  webhook: {
    enabled: boolean;
    url: string;
    secret: string;
    msg_type: string;
  };
  rules: {
    consecutive_failures: number;
    daily_summary: boolean;
    weekly_summary: boolean;
  };
}

export default function NotificationPage() {
  const [config, setConfig] = useState<NotifyConfig | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState("");
  const [testResult, setTestResult] = useState("");

  useEffect(() => {
    apiClient
      .get("/admin/notification-config")
      .then((r: unknown) => setConfig(r as NotifyConfig))
      .catch(() => setError("加载通知配置失败"))
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async () => {
    if (!config) return;
    setSaving(true);
    try {
      await apiClient.put("/admin/notification-config", config);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch {
      setError("保存失败");
    } finally {
      setSaving(false);
    }
  };

  const handleTest = async (channel: "email" | "webhook") => {
    setTestResult("");
    try {
      const r = await apiClient.post(`/admin/notification-test?channel=${channel}`);
      const data = r as unknown as { sent: boolean };
      setTestResult(data.sent ? `${channel} 测试成功` : `${channel} 测试失败（请检查配置）`);
    } catch {
      setTestResult(`${channel} 测试请求失败`);
    }
  };

  const updateEmail = (patch: Partial<NotifyConfig["email"]>) => {
    if (!config) return;
    setConfig({ ...config, email: { ...config.email, ...patch } });
  };

  const updateWebhook = (patch: Partial<NotifyConfig["webhook"]>) => {
    if (!config) return;
    setConfig({ ...config, webhook: { ...config.webhook, ...patch } });
  };

  const updateRules = (patch: Partial<NotifyConfig["rules"]>) => {
    if (!config) return;
    setConfig({ ...config, rules: { ...config.rules, ...patch } });
  };

  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage message={error} />;
  if (!config) return <ErrorMessage message="配置加载失败" />;

  return (
    <div>
      <h1 className="mb-6 text-xl font-bold text-slate-900">通知设置</h1>

      {/* 电子邮件 */}
      <div className="mb-6 rounded-xl border border-slate-200 bg-white p-6">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-700">电子邮件通知</h2>
          <label className="relative inline-flex cursor-pointer items-center">
            <input type="checkbox" checked={config.email.enabled} onChange={(e) => updateEmail({ enabled: e.target.checked })} className="peer sr-only" />
            <div className="h-5 w-9 rounded-full bg-slate-200 peer-checked:bg-primary-600 peer-focus:ring-2 peer-focus:ring-primary-300 after:absolute after:top-0.5 after:left-0.5 after:h-4 after:w-4 after:rounded-full after:bg-white after:transition-all peer-checked:after:translate-x-4" />
          </label>
        </div>
        {config.email.enabled && (
          <div className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="mb-1 block text-xs text-slate-500">SMTP 服务器</label>
                <input value={config.email.smtp_host} onChange={(e) => updateEmail({ smtp_host: e.target.value })} className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm" placeholder="smtp.example.com" />
              </div>
              <div>
                <label className="mb-1 block text-xs text-slate-500">端口</label>
                <input type="number" value={config.email.smtp_port} onChange={(e) => updateEmail({ smtp_port: parseInt(e.target.value) || 587 })} className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm" />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="mb-1 block text-xs text-slate-500">用户名</label>
                <input value={config.email.smtp_user} onChange={(e) => updateEmail({ smtp_user: e.target.value })} className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm" />
              </div>
              <div>
                <label className="mb-1 block text-xs text-slate-500">密码</label>
                <input type="password" value={config.email.smtp_password} onChange={(e) => updateEmail({ smtp_password: e.target.value })} className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm" />
              </div>
            </div>
            <div>
              <label className="mb-1 block text-xs text-slate-500">发件人</label>
              <input value={config.email.from_addr} onChange={(e) => updateEmail({ from_addr: e.target.value })} className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm" />
            </div>
            <div>
              <label className="mb-1 block text-xs text-slate-500">收件人</label>
              <input value={config.email.to_addrs} onChange={(e) => updateEmail({ to_addrs: e.target.value })} className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm" placeholder="admin@example.com" />
            </div>
            <button onClick={() => handleTest("email")} className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs text-slate-600 hover:bg-slate-50">发送测试邮件</button>
          </div>
        )}
      </div>

      {/* Webhook */}
      <div className="mb-6 rounded-xl border border-slate-200 bg-white p-6">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-700">Webhook 通知（钉钉/飞书/Slack）</h2>
          <label className="relative inline-flex cursor-pointer items-center">
            <input type="checkbox" checked={config.webhook.enabled} onChange={(e) => updateWebhook({ enabled: e.target.checked })} className="peer sr-only" />
            <div className="h-5 w-9 rounded-full bg-slate-200 peer-checked:bg-primary-600 peer-focus:ring-2 peer-focus:ring-primary-300 after:absolute after:top-0.5 after:left-0.5 after:h-4 after:w-4 after:rounded-full after:bg-white after:transition-all peer-checked:after:translate-x-4" />
          </label>
        </div>
        {config.webhook.enabled && (
          <div className="space-y-3">
            <div>
              <label className="mb-1 block text-xs text-slate-500">Webhook URL</label>
              <input value={config.webhook.url} onChange={(e) => updateWebhook({ url: e.target.value })} className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm font-mono" placeholder="https://hooks.example.com/..." />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="mb-1 block text-xs text-slate-500">签名密钥</label>
                <input type="password" value={config.webhook.secret} onChange={(e) => updateWebhook({ secret: e.target.value })} className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm" />
              </div>
              <div>
                <label className="mb-1 block text-xs text-slate-500">消息类型</label>
                <select value={config.webhook.msg_type} onChange={(e) => updateWebhook({ msg_type: e.target.value })} className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm">
                  <option value="text">文本</option>
                  <option value="markdown">Markdown</option>
                </select>
              </div>
            </div>
            <button onClick={() => handleTest("webhook")} className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs text-slate-600 hover:bg-slate-50">发送测试消息</button>
          </div>
        )}
      </div>

      {/* 告警规则 */}
      <div className="mb-6 rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="mb-4 text-sm font-semibold text-slate-700">告警规则</h2>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-slate-700">连续失败阈值</p>
              <p className="text-xs text-slate-400">采集任务连续失败 N 次后触发告警</p>
            </div>
            <input type="number" min={1} max={10} value={config.rules.consecutive_failures} onChange={(e) => updateRules({ consecutive_failures: parseInt(e.target.value) || 3 })} className="w-16 rounded-md border border-slate-300 px-2 py-1 text-sm text-center" />
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-slate-700">每日摘要推送</p>
              <p className="text-xs text-slate-400">每天定时发送采集统计摘要</p>
            </div>
            <label className="relative inline-flex cursor-pointer items-center">
              <input type="checkbox" checked={config.rules.daily_summary} onChange={(e) => updateRules({ daily_summary: e.target.checked })} className="peer sr-only" />
              <div className="h-5 w-9 rounded-full bg-slate-200 peer-checked:bg-primary-600" />
            </label>
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-slate-700">每周摘要推送</p>
              <p className="text-xs text-slate-400">每周定时发送采集周报</p>
            </div>
            <label className="relative inline-flex cursor-pointer items-center">
              <input type="checkbox" checked={config.rules.weekly_summary} onChange={(e) => updateRules({ weekly_summary: e.target.checked })} className="peer sr-only" />
              <div className="h-5 w-9 rounded-full bg-slate-200 peer-checked:bg-primary-600" />
            </label>
          </div>
        </div>
      </div>

      {/* 保存按钮 + 测试结果 */}
      <div className="flex items-center justify-between">
        <div>
          {testResult && (
            <span className={`text-xs ${testResult.includes("成功") ? "text-green-600" : "text-red-500"}`}>
              {testResult}
            </span>
          )}
        </div>
        <button
          onClick={handleSave}
          disabled={saving}
          className={`rounded-lg px-5 py-2.5 text-sm font-medium transition-colors ${
            saving ? "bg-slate-100 text-slate-400 cursor-not-allowed" : "bg-primary-600 text-white hover:bg-primary-700"
          }`}
        >
          {saved ? "已保存 ✓" : saving ? "保存中..." : "保存配置"}
        </button>
      </div>
    </div>
  );
}
