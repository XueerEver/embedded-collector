import { useState, useEffect } from "react";
import { getProducts, compareProducts } from "@/api/products";
import type { Product } from "@/types";
import { LoadingSpinner, EmptyState, ErrorMessage } from "@/components/common/StatusComponents";
import { GradeBadge } from "@/components/common/Badges";

export default function ComparePage() {
  const [search, setSearch] = useState("");
  const [suggestions, setSuggestions] = useState<Product[]>([]);
  const [selected, setSelected] = useState<Product[]>([]);
  const [comparing, setComparing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // 搜索建议
  useEffect(() => {
    if (search.length < 2) { setSuggestions([]); return; }
    const timer = setTimeout(() => {
      getProducts({ keyword: search, page_size: 10 })
        .then((d) => {
          setSuggestions(d.items || []);
        })
        .catch(() => {});
    }, 300);
    return () => clearTimeout(timer);
  }, [search]);

  function addProduct(product: Product) {
    if (selected.find((p) => p.id === product.id)) return;
    if (selected.length >= 5) return;
    setSelected([...selected, product]);
    setSearch("");
    setSuggestions([]);
  }

  function removeProduct(id: string) {
    setSelected(selected.filter((p) => p.id !== id));
  }

  async function startCompare() {
    if (selected.length < 2) return;
    setComparing(true);
    setLoading(true);
    setError("");
    try {
      const ids = selected.map((p) => p.id);
      const res = await compareProducts(ids);
      setSelected(res);
    } catch {
      setError("对比查询失败");
    } finally {
      setLoading(false);
    }
  }

  // 收集所有 spec key 用于矩阵表头
  const allSpecKeys = selected.reduce<string[]>((keys, p) => {
    if (p.specs) {
      Object.keys(p.specs).forEach((k) => {
        if (!keys.includes(k)) keys.push(k);
      });
    }
    return keys;
  }, []);

  // 计算列均值用于高亮
  function calcMean(values: number[]): number {
    const nums = values.filter((v) => !isNaN(v));
    if (nums.length === 0) return 0;
    return nums.reduce((a, b) => a + b, 0) / nums.length;
  }

  const numericSpecKeys = allSpecKeys.filter((k) =>
    selected.every((p) => p.specs?.[k] != null && !isNaN(Number(p.specs[k])))
  );
  const specMeans = numericSpecKeys.reduce<Record<string, number>>((acc, k) => {
    acc[k] = calcMean(selected.map((p) => Number(p.specs?.[k])));
    return acc;
  }, {});

  function cellClass(key: string, value: unknown): string {
    const num = Number(value);
    if (isNaN(num) || specMeans[key] == null) return "";
    if (num > specMeans[key] * 1.05) return "bg-green-50 text-green-700 font-medium";
    if (num < specMeans[key] * 0.95) return "bg-red-50 text-red-700 font-medium";
    return "";
  }

  function exportExcel() {
    if (selected.length === 0) return;
    const headers = ["规格项", ...selected.map((p) => p.name)];
    const rows = allSpecKeys.map((key) => [
      key,
      ...selected.map((p) => String(p.specs?.[key] ?? "-")),
    ]);

    // 添加资料丰富度行
    rows.push([
      "资料丰富度",
      ...selected.map((p) => `${p.document_richness_grade ?? "-"} (${p.document_richness_score ?? "-"}分)`),
    ]);

    const csv = [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");
    const blob = new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "产品对比.csv";
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="mx-auto max-w-6xl">
      <h1 className="mb-6 text-xl font-bold text-slate-900">产品对比工具</h1>

      {/* 搜索添加 */}
      <div className="mb-4">
        <div className="relative">
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="输入产品型号搜索并添加（最多5个）..."
            className="w-full rounded-lg border border-slate-300 px-4 py-2.5 text-sm shadow-sm focus:border-primary-500 focus:outline-none"
          />
          {suggestions.length > 0 && (
            <div className="absolute left-0 right-0 top-full z-10 mt-1 rounded-lg border border-slate-200 bg-white shadow-lg">
              {suggestions.slice(0, 8).map((p) => (
                <button
                  key={p.id}
                  onClick={() => addProduct(p)}
                  className="flex w-full items-center gap-3 px-4 py-2 text-left text-sm hover:bg-slate-50"
                >
                  <span className="font-medium text-slate-700">{p.name}</span>
                  <span className="text-xs text-slate-400">{p.series}</span>
                  <span className="text-xs text-slate-400">{p.category}</span>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* 已选产品 */}
      <div className="mb-6 flex flex-wrap items-center gap-2">
        {selected.map((p) => (
          <span
            key={p.id}
            className="inline-flex items-center gap-1.5 rounded-full bg-primary-50 px-3 py-1 text-sm font-medium text-primary-700"
          >
            {p.name}
            <button
              onClick={() => removeProduct(p.id)}
              className="text-primary-400 hover:text-primary-600"
            >
              ×
            </button>
          </span>
        ))}
        {selected.length < 2 && (
          <span className="text-xs text-slate-400">请至少添加 2 个产品进行对比</span>
        )}
      </div>

      {/* 开始对比按钮 */}
      <div className="mb-6 flex gap-3">
        <button
          onClick={startCompare}
          disabled={selected.length < 2}
          className="rounded-lg bg-primary-600 px-6 py-2 text-sm font-medium text-white hover:bg-primary-700 disabled:opacity-50"
        >
          开始对比
        </button>
        {selected.length >= 2 && (
          <button
            onClick={exportExcel}
            className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-600 hover:bg-slate-50"
          >
            导出 CSV
          </button>
        )}
      </div>

      {loading && <LoadingSpinner />}
      {error && <ErrorMessage message={error} />}

      {/* 对比矩阵 */}
      {comparing && !loading && selected.length >= 2 && (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <table className="w-full text-sm">
            <thead className="border-b bg-slate-50">
              <tr>
                <th className="sticky left-0 bg-slate-50 px-4 py-3 text-left font-medium text-slate-600">
                  规格项
                </th>
                {selected.map((p) => (
                  <th key={p.id} className="px-4 py-3 text-left font-medium text-slate-600">
                    {p.name}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr className="border-t">
                <td className="sticky left-0 bg-white px-4 py-2 font-medium text-slate-500">系列</td>
                {selected.map((p) => (
                  <td key={p.id} className="px-4 py-2 text-slate-700">{p.series || "-"}</td>
                ))}
              </tr>
              <tr className="border-t">
                <td className="sticky left-0 bg-white px-4 py-2 font-medium text-slate-500">类别</td>
                {selected.map((p) => (
                  <td key={p.id} className="px-4 py-2 text-slate-700">{p.category || "-"}</td>
                ))}
              </tr>
              <tr className="border-t">
                <td className="sticky left-0 bg-white px-4 py-2 font-medium text-slate-500">状态</td>
                {selected.map((p) => (
                  <td key={p.id} className="px-4 py-2">
                    {p.status === "active" ? "✅ 量产" : p.status === "eol" ? "⚠️ 停产" : "🔵 预发布"}
                  </td>
                ))}
              </tr>
              {allSpecKeys.map((key) => (
                <tr key={key} className="border-t">
                  <td className="sticky left-0 bg-white px-4 py-2 font-medium text-slate-500">{key}</td>
                  {selected.map((p) => (
                    <td
                      key={p.id}
                      className={`px-4 py-2 text-slate-700 ${cellClass(key, p.specs?.[key])}`}
                    >
                      {p.specs?.[key] != null ? String(p.specs[key]) : "-"}
                    </td>
                  ))}
                </tr>
              ))}
              {/* 资料丰富度行 */}
              <tr className="border-t bg-slate-50 font-medium">
                <td className="sticky left-0 bg-slate-50 px-4 py-2 text-slate-600">
                  资料丰富度
                </td>
                {selected.map((p) => (
                  <td key={p.id} className="px-4 py-2">
                    <div className="flex items-center gap-2">
                      <GradeBadge grade={p.document_richness_grade} />
                      <span className="text-xs text-slate-500">{p.document_richness_score ?? "-"}分</span>
                    </div>
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      )}

      {!comparing && !loading && selected.length === 0 && (
        <EmptyState message="搜索产品型号开始对比" />
      )}
    </div>
  );
}
