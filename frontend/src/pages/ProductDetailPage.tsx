import { useState, useEffect } from "react";
import { useParams, Link } from "react-router-dom";
import { getProduct } from "@/api/products";
import { getProductLearningPath } from "@/api/learning-resources";
import type { Product, Article, PaginatedData, ProductLearningPath } from "@/types";
import { LoadingSpinner, ErrorMessage } from "@/components/common/StatusComponents";
import { GradeBadge, StatusBadge } from "@/components/common/Badges";
import dayjs from "dayjs";
import apiClient from "@/api/client";

/** 平台图标映射 */
const platformIcon: Record<string, string> = {
  "B站": "📺",
  "YouTube": "🎬",
  "CSDN": "📝",
  "知乎": "📖",
  "官网": "🏛️",
};

export default function ProductDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [product, setProduct] = useState<Product | null>(null);
  const [articles, setArticles] = useState<Article[]>([]);
  const [learningPath, setLearningPath] = useState<ProductLearningPath | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    Promise.all([
      getProduct(id),
      apiClient.get("/articles", { params: { product_ids: id, page_size: 10 } }),
      getProductLearningPath(id).catch(() => null),
    ])
      .then(([prodRes, artRes, lpRes]) => {
        setProduct(prodRes);
        setArticles((artRes as unknown as PaginatedData<Article>).items || []);
        setLearningPath(lpRes as unknown as ProductLearningPath);
      })
      .catch(() => setError("加载产品信息失败"))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage message={error} />;
  if (!product) return <ErrorMessage message="产品不存在" />;

  /** 渲染星级 */
  const renderStars = (score: number) => {
    const stars = Math.round(score);
    return "★".repeat(stars) + "☆".repeat(5 - stars);
  };

  /** 格式化时长 */
  const formatDuration = (seconds?: number) => {
    if (!seconds) return "";
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m}:${String(s).padStart(2, "0")}`;
  };

  return (
    <div className="mx-auto max-w-4xl">
      {/* 标题行 */}
      <div className="mb-6 flex flex-wrap items-center gap-3">
        <h1 className="text-xl font-bold text-slate-900">{product.name}</h1>
        <StatusBadge status={product.status} />
        <GradeBadge grade={product.document_richness_grade} />
      </div>

      {/* 基本规格 */}
      <div className="mb-6 rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="mb-3 text-sm font-semibold text-slate-700">基本规格</h2>
        <div className="grid grid-cols-2 gap-x-6 gap-y-2 text-sm tablet:grid-cols-4">
          <div>
            <span className="text-slate-400">类别</span>
            <p className="font-medium text-slate-700">{product.category || "-"}</p>
          </div>
          <div>
            <span className="text-slate-400">系列</span>
            <p className="font-medium text-slate-700">{product.series || "-"}</p>
          </div>
          {product.specs && Object.entries(product.specs).slice(0, 8).map(([key, value]) => (
            <div key={key}>
              <span className="text-slate-400">{key}</span>
              <p className="font-medium text-slate-700">{String(value)}</p>
            </div>
          ))}
        </div>
      </div>

      {/* 文档链接 */}
      <div className="mb-6 rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="mb-3 text-sm font-semibold text-slate-700">官方文档</h2>
        <div className="flex flex-wrap gap-3">
          {product.datasheet_url && (
            <a href={product.datasheet_url} target="_blank" rel="noopener noreferrer"
              className="inline-flex items-center rounded-lg border border-primary-200 bg-primary-50 px-4 py-2 text-sm font-medium text-primary-700 hover:bg-primary-100">
              数据手册 →
            </a>
          )}
          {product.reference_manual_url && (
            <a href={product.reference_manual_url} target="_blank" rel="noopener noreferrer"
              className="inline-flex items-center rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-600 hover:bg-slate-50">
              参考手册 →
            </a>
          )}
          {!product.datasheet_url && !product.reference_manual_url && (
            <p className="text-sm text-slate-400">暂无文档链接</p>
          )}
        </div>
      </div>

      {/* 资料丰富度 */}
      {product.document_richness_detail && Object.keys(product.document_richness_detail).length > 0 && (
        <div className="mb-6 rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="mb-3 text-sm font-semibold text-slate-700">
            资料丰富度{" "}
            <span className="text-slate-500 font-normal">
              ({product.document_richness_score ?? "-"} 分 · {product.document_richness_grade ?? "-"} 级)
            </span>
          </h2>
          <div className="space-y-2">
            {Object.entries(product.document_richness_detail).map(([dim, score]) => (
              <div key={dim} className="flex items-center gap-3">
                <span className="w-20 shrink-0 text-xs text-slate-500">{dim}</span>
                <div className="flex-1">
                  <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                    <div className="h-full rounded-full bg-primary-500 transition-all"
                      style={{ width: `${Math.min(Number(score), 100)}%` }} />
                  </div>
                </div>
                <span className="w-8 text-right text-xs font-medium text-slate-600">{score}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ═══ 学习资源中心 ═══ */}
      {learningPath && learningPath.groups.some((g) => g.resources.length > 0) && (
        <div className="mb-6 rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="mb-4 text-sm font-semibold text-slate-700">
            📚 学习资源中心
            <span className="ml-2 text-xs font-normal text-slate-400">
              {learningPath.groups.reduce((sum, g) => sum + g.resources.length, 0)} 个资源
            </span>
          </h2>

          <div className="space-y-5">
            {learningPath.groups
              .filter((g) => g.resources.length > 0)
              .map((group) => (
                <div key={group.step.step} className="rounded-lg border border-slate-100 bg-slate-50 p-4">
                  <h3 className="mb-3 flex items-center gap-2 text-sm font-medium text-slate-700">
                    <span className="flex h-6 w-6 items-center justify-center rounded-full bg-primary-100 text-xs font-bold text-primary-700">
                      {group.step.order}
                    </span>
                    {group.step.label}
                    <span className="text-xs font-normal text-slate-400">
                      ({group.resources.length})
                    </span>
                  </h3>

                  <div className="space-y-2">
                    {group.resources.map((res) => (
                      <a
                        key={res.id}
                        href={res.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-start gap-3 rounded-md bg-white p-3 transition-colors hover:bg-primary-50"
                      >
                        {/* 平台图标 */}
                        <span className="mt-0.5 text-lg">
                          {platformIcon[res.platform || ""] || "📄"}
                        </span>

                        {/* 内容 */}
                        <div className="min-w-0 flex-1">
                          <p className="text-sm font-medium text-slate-700 line-clamp-1">
                            {res.title}
                          </p>
                          <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-slate-400">
                            <span>{res.platform}</span>
                            {res.author && <span>· {res.author}</span>}
                            {res.type === "video" && res.duration_seconds && (
                              <span>· {formatDuration(res.duration_seconds)}</span>
                            )}
                            {res.type && (
                              <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] text-slate-500">
                                {res.type === "video" ? "视频" : res.type === "article" ? "文章" : "文档"}
                              </span>
                            )}
                          </div>

                          {/* 标签 */}
                          {res.tags.length > 0 && (
                            <div className="mt-1.5 flex flex-wrap gap-1">
                              {res.tags.map((tag) => (
                                <span key={tag} className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] text-slate-500">
                                  #{tag}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>

                        {/* 评分星级 + 播放量 */}
                        <div className="shrink-0 text-right">
                          {res.metadata?.quality_score != null && (
                            <p className="text-xs text-amber-500 font-medium">
                              {renderStars(res.metadata.quality_score)}
                            </p>
                          )}
                          {res.metadata?.play_count != null && (
                            <p className="text-[10px] text-slate-400">
                              {(res.metadata.play_count / 10000).toFixed(1)}万次
                            </p>
                          )}
                        </div>
                      </a>
                    ))}
                  </div>
                </div>
              ))}
          </div>
        </div>
      )}

      {/* 相关资讯 */}
      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="mb-3 text-sm font-semibold text-slate-700">相关资讯</h2>
        {articles.length === 0 ? (
          <p className="text-sm text-slate-400">暂无相关资讯</p>
        ) : (
          <div className="space-y-3">
            {articles.map((a) => (
              <div key={a.id} className="border-b border-slate-100 pb-3 last:border-0 last:pb-0">
                <a href={a.url} target="_blank" rel="noopener noreferrer"
                  className="text-sm font-medium text-slate-700 hover:text-primary-600">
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

      {/* 快捷操作 */}
      <div className="mt-6 flex gap-3">
        <Link to={`/products/compare?add=${product.id}`}
          className="rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white hover:bg-primary-700">
          加入对比
        </Link>
        <Link to={`/manufacturers/${product.manufacturer_id}`}
          className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-600 hover:bg-slate-50">
          查看厂商 →
        </Link>
      </div>
    </div>
  );
}
