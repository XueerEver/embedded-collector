import { useState, useEffect } from "react";
import apiClient from "@/api/client";
import { LoadingSpinner, ErrorMessage } from "@/components/common/StatusComponents";

interface DimensionWeight {
  name: string;
  label: string;
  weight: number;
  description: string;
}

interface ComputeResult {
  message: string;
  result: {
    updated: number;
    products: {
      id: string;
      name: string;
      score: number;
      grade: string;
      details: Record<string, number>;
    }[];
    elapsed_ms: number;
  };
}

const DEFAULT_WEIGHTS: DimensionWeight[] = [
  { name: "official_docs", label: "官方文档", weight: 30, description: "PDF链接数、数据手册、应用笔记、勘误表、参考手册完备度" },
  { name: "software_tools", label: "软件与工具", weight: 25, description: "驱动库(HAL/LL等)、SDK、配置工具(CubeMX等)、IDE支持包" },
  { name: "reference_designs", label: "参考设计", weight: 20, description: "官方开发板数量、开源硬件设计文件、参考方案文档" },
  { name: "chinese_materials", label: "中文资料", weight: 15, description: "中文文档占比、中文教程数量" },
  { name: "community", label: "社区生态", weight: 10, description: "FAQ/知识库条目量、官方论坛帖数、问答响应时间" },
];

export default function ScoresPage() {
  const [weights, setWeights] = useState<DimensionWeight[]>(DEFAULT_WEIGHTS);
  const [saved, setSaved] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [computeResult, setComputeResult] = useState<ComputeResult | null>(null);
  const [computing, setComputing] = useState(false);

  useEffect(() => {
    apiClient
      .get("/admin/scoring-weights")
      .then((r: unknown) => { const data = r as DimensionWeight[]; if (data && data.length > 0) setWeights(data); })
      .catch(() => { /* 默认权重即可 */ })
      .finally(() => setLoading(false));
  }, []);

  const handleWeightChange = (index: number, value: number) => {
    const newWeights = [...weights];
    newWeights[index] = { ...newWeights[index], weight: value };
    setWeights(newWeights);
  };

  const totalWeight = weights.reduce((sum, w) => sum + w.weight, 0);
  const isValid = totalWeight === 100;

  const handleSave = async () => {
    if (!isValid) return;
    try {
      await apiClient.put("/admin/scoring-weights", weights);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch {
      setError("保存配置失败");
    }
  };

  const handleCompute = async () => {
    setComputing(true);
    setComputeResult(null);
    setError("");
    try {
      const r = await apiClient.post("/admin/compute-scores");
      const data = r as unknown as ComputeResult;
      setComputeResult(data);
    } catch {
      setError("评分计算失败");
    } finally {
      setComputing(false);
    }
  };

  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage message={error} />;

  return (
    <div>
      <h1 className="mb-6 text-xl font-bold text-slate-900">评分权重配置</h1>

      {/* 权重配置卡片 */}
      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <p className="mb-4 text-sm text-slate-500">
          配置资料丰富度评分的各维度权重。所有维度权重总和必须等于 100%。
        </p>

        <div className="space-y-4">
          {weights.map((w, i) => (
            <div key={w.name} className="flex items-start gap-4 rounded-lg border border-slate-100 bg-slate-50 p-4">
              <div className="flex-1">
                <p className="text-sm font-medium text-slate-700">{w.label}</p>
                <p className="mt-0.5 text-xs text-slate-400">{w.description}</p>
              </div>
              <div className="flex items-center gap-2">
                <input
                  type="number"
                  min={0}
                  max={100}
                  value={w.weight}
                  onChange={(e) => handleWeightChange(i, parseInt(e.target.value) || 0)}
                  className="w-16 rounded-md border border-slate-300 px-2 py-1 text-sm text-center"
                />
                <span className="text-sm text-slate-400">%</span>
              </div>
            </div>
          ))}
        </div>

        <div className="mt-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-sm text-slate-500">总权重：</span>
            <span className={`text-sm font-bold ${isValid ? "text-green-600" : "text-red-500"}`}>
              {totalWeight}%
            </span>
            {!isValid && (
              <span className="text-xs text-red-400">（必须等于 100%）</span>
            )}
          </div>
          <button
            onClick={handleSave}
            disabled={!isValid}
            className={`rounded-lg px-4 py-2 text-sm font-medium transition-colors ${
              isValid
                ? "bg-primary-600 text-white hover:bg-primary-700"
                : "bg-slate-100 text-slate-400 cursor-not-allowed"
            }`}
          >
            {saved ? "已保存 ✓" : "保存配置"}
          </button>
        </div>
      </div>

      {/* 执行评分卡片 */}
      <div className="mt-6 rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="mb-3 text-sm font-semibold text-slate-700">执行产品评分</h2>
        <p className="mb-4 text-xs text-slate-400">
          基于当前权重配置，对所有产品的资料丰富度进行重新评分。评分结果将写入产品数据。
        </p>
        <button
          onClick={handleCompute}
          disabled={computing}
          className={`rounded-lg px-5 py-2.5 text-sm font-medium transition-colors ${
            computing
              ? "bg-slate-100 text-slate-400 cursor-not-allowed"
              : "bg-primary-600 text-white hover:bg-primary-700"
          }`}
        >
          {computing ? "计算中..." : "执行评分"}
        </button>

        {/* 评分结果展示 */}
        {computeResult && (
          <div className="mt-4 rounded-lg border border-green-200 bg-green-50 p-4">
            <p className="text-sm font-medium text-green-800">
              {computeResult.message}（耗时 {computeResult.result.elapsed_ms}ms）
            </p>
            <div className="mt-3 overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-green-200 text-left text-green-600">
                    <th className="py-1 pr-3">产品名称</th>
                    <th className="py-1 pr-3">总分</th>
                    <th className="py-1 pr-3">等级</th>
                    <th className="py-1 pr-3">官方文档</th>
                    <th className="py-1 pr-3">软件工具</th>
                    <th className="py-1 pr-3">参考设计</th>
                    <th className="py-1 pr-3">中文资料</th>
                    <th className="py-1">社区生态</th>
                  </tr>
                </thead>
                <tbody>
                  {computeResult.result.products.map((p) => (
                    <tr key={p.id} className="border-t border-green-100">
                      <td className="py-1.5 pr-3 font-medium text-slate-700">{p.name}</td>
                      <td className="py-1.5 pr-3 font-bold text-slate-900">{p.score}</td>
                      <td className="py-1.5 pr-3">
                        <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-bold ${
                          p.grade === "S" ? "bg-purple-100 text-purple-700" :
                          p.grade === "A" ? "bg-blue-100 text-blue-700" :
                          p.grade === "B" ? "bg-green-100 text-green-700" :
                          p.grade === "C" ? "bg-yellow-100 text-yellow-700" :
                          "bg-red-100 text-red-700"
                        }`}>
                          {p.grade}
                        </span>
                      </td>
                      <td className="py-1.5 pr-3 text-slate-500">{p.details.official_docs?.toFixed(0)}</td>
                      <td className="py-1.5 pr-3 text-slate-500">{p.details.software_tools?.toFixed(0)}</td>
                      <td className="py-1.5 pr-3 text-slate-500">{p.details.reference_designs?.toFixed(0)}</td>
                      <td className="py-1.5 pr-3 text-slate-500">{p.details.chinese_materials?.toFixed(0)}</td>
                      <td className="py-1.5 text-slate-500">{p.details.community?.toFixed(0)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
