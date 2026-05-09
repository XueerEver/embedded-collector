import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { getProducts } from "@/api/products";
import type { Product } from "@/types";
import { LoadingSpinner, EmptyState, ErrorMessage } from "@/components/common/StatusComponents";
import { GradeBadge, StatusBadge } from "@/components/common/Badges";
import Pagination from "@/components/common/Pagination";

const PAGE_SIZE = 20;

export default function ProductListPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [keyword, setKeyword] = useState("");
  const [grade, setGrade] = useState("");
  const [status, setStatus] = useState("");
  const [category] = useState("");

  useEffect(() => {
    setLoading(true);
    setError("");
    getProducts({
      page,
      page_size: PAGE_SIZE,
      keyword: keyword || undefined,
      grade: grade || undefined,
      status: status || undefined,
      category: category || undefined,
    })
      .then((d) => {
        setProducts(d.items);
        setTotal(d.total);
      })
      .catch(() => setError("加载产品列表失败"))
      .finally(() => setLoading(false));
  }, [page, keyword, grade, status, category]);

  return (
    <div>
      <div className="mb-6 flex flex-col gap-3 tablet:flex-row tablet:items-center tablet:justify-between">
        <h1 className="text-xl font-bold text-slate-900">产品目录</h1>
        <div className="flex flex-wrap gap-2">
          <input
            type="text"
            placeholder="搜索产品型号..."
            value={keyword}
            onChange={(e) => { setKeyword(e.target.value); setPage(1); }}
            className="w-48 rounded-lg border border-slate-200 px-3 py-1.5 text-sm focus:border-primary-500 focus:outline-none"
          />
          <select
            value={grade}
            onChange={(e) => { setGrade(e.target.value); setPage(1); }}
            className="rounded-lg border border-slate-200 px-3 py-1.5 text-sm focus:border-primary-500 focus:outline-none"
          >
            <option value="">全部等级</option>
            <option value="S">S 级</option>
            <option value="A">A 级</option>
            <option value="B">B 级</option>
            <option value="C">C 级</option>
            <option value="D">D 级</option>
          </select>
          <select
            value={status}
            onChange={(e) => { setStatus(e.target.value); setPage(1); }}
            className="rounded-lg border border-slate-200 px-3 py-1.5 text-sm focus:border-primary-500 focus:outline-none"
          >
            <option value="">全部状态</option>
            <option value="active">量产</option>
            <option value="eol">停产</option>
            <option value="preview">预发布</option>
          </select>
        </div>
      </div>

      {loading && <LoadingSpinner />}
      {error && <ErrorMessage message={error} />}
      {!loading && !error && products.length === 0 && <EmptyState message="暂无产品数据" />}

      <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
        <table className="w-full text-sm">
          <thead className="border-b bg-slate-50">
            <tr>
              <th className="px-4 py-3 text-left font-medium text-slate-600">产品型号</th>
              <th className="px-4 py-3 text-left font-medium text-slate-600">系列</th>
              <th className="px-4 py-3 text-left font-medium text-slate-600">类别</th>
              <th className="px-4 py-3 text-left font-medium text-slate-600">状态</th>
              <th className="px-4 py-3 text-left font-medium text-slate-600">资料丰富度</th>
            </tr>
          </thead>
          <tbody>
            {products.map((p) => (
              <tr key={p.id} className="border-t hover:bg-slate-50">
                <td className="px-4 py-2.5">
                  <Link to={`/products/${p.id}`} className="font-medium text-primary-600 hover:underline">
                    {p.name}
                  </Link>
                </td>
                <td className="px-4 py-2.5 text-slate-500">{p.series || "-"}</td>
                <td className="px-4 py-2.5 text-slate-500">{p.category || "-"}</td>
                <td className="px-4 py-2.5">
                  <StatusBadge status={p.status} />
                </td>
                <td className="px-4 py-2.5">
                  <div className="flex items-center gap-2">
                    <GradeBadge grade={p.document_richness_grade} />
                    {p.document_richness_score != null && (
                      <span className="text-xs text-slate-400">{p.document_richness_score}分</span>
                    )}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <Pagination page={page} total={total} pageSize={PAGE_SIZE} onPageChange={setPage} />
    </div>
  );
}
