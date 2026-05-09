import { useState, useEffect } from "react";
import { useParams, Link } from "react-router-dom";
import { getManufacturer } from "@/api/manufacturers";
import type { Manufacturer, Product, Article, PaginatedData } from "@/types";
import { LoadingSpinner, ErrorMessage } from "@/components/common/StatusComponents";
import { TagBadge, GradeBadge } from "@/components/common/Badges";
import dayjs from "dayjs";
import apiClient from "@/api/client";

export default function ManufacturerDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [manufacturer, setManufacturer] = useState<Manufacturer | null>(null);
  const [products, setProducts] = useState<Product[]>([]);
  const [articles, setArticles] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    Promise.all([
      getManufacturer(id),
      apiClient.get(`/manufacturers/${id}/products`),
      apiClient.get(`/articles`, { params: { manufacturer_ids: id, page_size: 10 } }),
    ])
      .then(([manRes, prodRes, artRes]) => {
        setManufacturer(manRes);
        setProducts((prodRes as unknown as Product[]) || []);
        setArticles((artRes as unknown as PaginatedData<Article>).items || []);
      })
      .catch(() => setError("加载厂商信息失败"))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage message={error} />;
  if (!manufacturer) return <ErrorMessage message="厂商不存在" />;

  return (
    <div className="mx-auto max-w-4xl">
      {/* 基本信息 */}
      <div className="mb-6 rounded-xl border border-slate-200 bg-white p-6">
        <div className="flex items-start gap-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-xl bg-slate-100 text-2xl font-bold text-slate-400">
            {manufacturer.short_name?.[0] || manufacturer.name[0]}
          </div>
          <div className="flex-1">
            <h1 className="text-xl font-bold text-slate-900">{manufacturer.short_name || manufacturer.name}</h1>
            <p className="mt-1 text-sm text-slate-500">{manufacturer.name}</p>
            <div className="mt-3 flex flex-wrap gap-3 text-xs text-slate-500">
              {manufacturer.country && <span>🌍 {manufacturer.country}</span>}
              {manufacturer.website && (
                <a href={manufacturer.website} target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline">
                  官网 →
                </a>
              )}
              {manufacturer.founded_year && <span>成立 {manufacturer.founded_year}</span>}
              {manufacturer.stock_code && <span>股票 {manufacturer.stock_code}</span>}
            </div>
          </div>
        </div>
        {manufacturer.description && <p className="mt-4 text-sm text-slate-600">{manufacturer.description}</p>}
        {manufacturer.tags?.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1">
            {manufacturer.tags.map((t) => <TagBadge key={t} name={t} />)}
          </div>
        )}
      </div>

      {/* 评分 */}
      {(manufacturer.score_tech || manufacturer.score_total) && (
        <div className="mb-6 rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="mb-3 text-sm font-semibold text-slate-700">厂商评分</h2>
          <div className="grid grid-cols-5 gap-3 text-center">
            {[
              { label: "技术领导力", value: manufacturer.score_tech },
              { label: "生态完善度", value: manufacturer.score_ecosystem },
              { label: "供货稳定性", value: manufacturer.score_supply },
              { label: "市场热度", value: manufacturer.score_market },
              { label: "总分", value: manufacturer.score_total },
            ].map((s) => (
              <div key={s.label} className="rounded-lg bg-slate-50 p-3">
                <p className="text-xs text-slate-500">{s.label}</p>
                <p className="mt-1 text-lg font-bold text-slate-800">{s.value ?? "-"}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 产品树 */}
      <div className="mb-6 rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="mb-3 text-sm font-semibold text-slate-700">产品系列 ({products.length})</h2>
        {products.length === 0 ? (
          <p className="text-sm text-slate-400">暂无产品数据</p>
        ) : (
          <div className="grid gap-2 mobile:grid-cols-1 tablet:grid-cols-2">
            {products.slice(0, 20).map((p) => (
              <Link
                key={p.id}
                to={`/products/${p.id}`}
                className="flex items-center justify-between rounded-lg border border-slate-100 px-3 py-2 text-sm hover:bg-slate-50"
              >
                <span className="font-medium text-slate-700">{p.name}</span>
                <div className="flex items-center gap-2">
                  {p.series && <span className="text-xs text-slate-400">{p.series}</span>}
                  <GradeBadge grade={p.document_richness_grade} />
                </div>
              </Link>
            ))}
            {products.length > 20 && (
              <p className="text-xs text-slate-400">还有 {products.length - 20} 个产品...</p>
            )}
          </div>
        )}
      </div>

      {/* 相关资讯 */}
      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="mb-3 text-sm font-semibold text-slate-700">近期动态</h2>
        {articles.length === 0 ? (
          <p className="text-sm text-slate-400">暂无相关资讯</p>
        ) : (
          <div className="space-y-3">
            {articles.map((a) => (
              <div key={a.id} className="border-b border-slate-100 pb-3 last:border-0 last:pb-0">
                <a
                  href={a.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-sm font-medium text-slate-700 hover:text-primary-600"
                >
                  {a.title}
                </a>
                <div className="mt-1 flex items-center gap-2 text-xs text-slate-400">
                  <span>{a.source}</span>
                  <span>{a.published_at ? dayjs(a.published_at).format("YYYY-MM-DD") : ""}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
