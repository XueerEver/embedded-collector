import { useState, type FormEvent } from "react";
import { getArticles } from "@/api/articles";
import { getProducts } from "@/api/products";
import type { Article, Product } from "@/types";
import { LoadingSpinner, EmptyState, ErrorMessage } from "@/components/common/StatusComponents";
import { TagBadge } from "@/components/common/Badges";
import dayjs from "dayjs";
import { Link } from "react-router-dom";

type ResultTab = "all" | "articles" | "products";

export default function SearchPage() {
  const [keyword, setKeyword] = useState("");
  const [tab, setTab] = useState<ResultTab>("all");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [articles, setArticles] = useState<Article[]>([]);
  const [products, setProducts] = useState<Product[]>([]);

  async function handleSearch(e?: FormEvent) {
    e?.preventDefault();
    if (!keyword.trim()) return;

    setLoading(true);
    setError("");

    try {
      if (tab === "all" || tab === "articles") {
        const articleRes = await getArticles({ keyword: keyword.trim(), page_size: 20 });
        setArticles(articleRes.items || []);
      }
      if (tab === "all" || tab === "products") {
        const productRes = await getProducts({ keyword: keyword.trim(), page_size: 20 });
        setProducts(productRes.items || []);
      }
    } catch {
      setError("搜索失败");
    } finally {
      setLoading(false);
    }
  }

  function highlight(text: string, kw: string) {
    if (!kw) return text;
    const parts = text.split(new RegExp(`(${kw.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")})`, "gi"));
    return parts.map((p, i) =>
      p.toLowerCase() === kw.toLowerCase() ? (
        <mark key={i} className="rounded-sm bg-yellow-200 px-0.5">{p}</mark>
      ) : (
        p
      )
    );
  }

  return (
    <div className="mx-auto max-w-4xl">
      {/* 搜索框 */}
      <form onSubmit={handleSearch} className="mb-6">
        <div className="flex gap-2">
          <input
            type="text"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            placeholder="搜索产品、资讯...  (支持语法: 厂商:ST, 标签:RISC-V)"
            className="flex-1 rounded-lg border border-slate-300 px-4 py-2.5 text-sm shadow-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
            autoFocus
          />
          <button
            type="submit"
            disabled={loading}
            className="rounded-lg bg-primary-600 px-6 py-2.5 text-sm font-medium text-white hover:bg-primary-700 disabled:opacity-60"
          >
            搜索
          </button>
        </div>
      </form>

      {/* Tab */}
      <div className="mb-4 flex gap-1 border-b border-slate-200">
        {(["all", "articles", "products"] as ResultTab[]).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 text-sm font-medium transition-colors ${
              tab === t
                ? "border-b-2 border-primary-600 text-primary-600"
                : "text-slate-500 hover:text-slate-700"
            }`}
          >
            {t === "all" ? "全部" : t === "articles" ? "资讯" : "产品"}
          </button>
        ))}
      </div>

      {loading && <LoadingSpinner />}
      {error && <ErrorMessage message={error} />}

      {/* 资讯结果 */}
      {(tab === "all" || tab === "articles") && articles.length > 0 && (
        <section className="mb-6">
          {tab === "all" && <h2 className="mb-3 text-sm font-semibold text-slate-600">资讯</h2>}
          <div className="space-y-3">
            {articles.map((a) => (
              <div key={a.id} className="rounded-lg border border-slate-200 bg-white p-4">
                <a
                  href={a.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-sm font-medium text-slate-900 hover:text-primary-600"
                >
                  {highlight(a.title, keyword)}
                </a>
                {a.summary && <p className="mt-1 text-xs text-slate-500 line-clamp-2">{a.summary}</p>}
                <div className="mt-2 flex flex-wrap items-center gap-2 text-xs text-slate-400">
                  <span>{a.source}</span>
                  <span>{a.published_at ? dayjs(a.published_at).format("YYYY-MM-DD") : ""}</span>
                  {a.tags?.slice(0, 3).map((t) => <TagBadge key={t} name={t} />)}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* 产品结果 */}
      {(tab === "all" || tab === "products") && products.length > 0 && (
        <section>
          {tab === "all" && <h2 className="mb-3 text-sm font-semibold text-slate-600">产品</h2>}
          <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
            <table className="w-full text-sm">
              <thead className="border-b bg-slate-50">
                <tr>
                  <th className="px-4 py-2 text-left font-medium text-slate-600">型号</th>
                  <th className="px-4 py-2 text-left font-medium text-slate-600">系列</th>
                  <th className="px-4 py-2 text-left font-medium text-slate-600">类别</th>
                  <th className="px-4 py-2 text-left font-medium text-slate-600">状态</th>
                </tr>
              </thead>
              <tbody>
                {products.map((p) => (
                  <tr key={p.id} className="border-t hover:bg-slate-50">
                    <td className="px-4 py-2">
                      <Link to={`/products/${p.id}`} className="text-primary-600 hover:underline">
                        {highlight(p.name, keyword)}
                      </Link>
                    </td>
                    <td className="px-4 py-2 text-slate-500">{p.series || "-"}</td>
                    <td className="px-4 py-2 text-slate-500">{p.category || "-"}</td>
                    <td className="px-4 py-2">
                      <span className={`inline-flex text-xs ${p.status === "active" ? "text-green-600" : p.status === "eol" ? "text-red-600" : "text-blue-600"}`}>
                        {p.status === "active" ? "量产" : p.status === "eol" ? "停产" : "预发布"}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {!loading && !error && articles.length === 0 && products.length === 0 && keyword && (
        <EmptyState message="未找到匹配结果" />
      )}
    </div>
  );
}
