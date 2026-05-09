import { useState, useEffect, useCallback } from "react";
import { getArticles } from "@/api/articles";
import { getTags } from "@/api/tags";
import type { Article, Tag } from "@/types";
import { LoadingSpinner, EmptyState, ErrorMessage } from "@/components/common/StatusComponents";
import { TagBadge } from "@/components/common/Badges";
import Pagination from "@/components/common/Pagination";
import dayjs from "dayjs";

const PAGE_SIZE = 20;

export default function FeedPage() {
  const [articles, setArticles] = useState<Article[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // 筛选
  const [keyword, setKeyword] = useState("");
  const [selectedTags, setSelectedTags] = useState<string[]>([]);
  const [sourceType, setSourceType] = useState("");
  const [sentiment, setSentiment] = useState("");
  const [sort, setSort] = useState<"published_at" | "like_count">("published_at");

  // 选项数据
  const [tags, setTags] = useState<Tag[]>([]);

  useEffect(() => {
    getTags().then((d: unknown) => setTags((d as Tag[]) || [])).catch(() => {});
  }, []);

  const fetchArticles = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const params: Record<string, unknown> = { page, page_size: PAGE_SIZE, sort, order: "desc" };
      if (keyword) params.keyword = keyword;
      if (selectedTags.length) params.tags = selectedTags;
      if (sourceType) params.source_type = sourceType;
      if (sentiment) params.sentiment = sentiment;

      const data = await getArticles(params as Parameters<typeof getArticles>[0]);
      setArticles(data.items);
      setTotal(data.total);
    } catch {
      setError("加载资讯失败");
    } finally {
      setLoading(false);
    }
  }, [page, keyword, selectedTags, sourceType, sentiment, sort]);

  useEffect(() => {
    fetchArticles();
  }, [fetchArticles]);

  function toggleTag(tagName: string) {
    setSelectedTags((prev) =>
      prev.includes(tagName) ? prev.filter((t) => t !== tagName) : [...prev, tagName]
    );
    setPage(1);
  }

  return (
    <div className="flex flex-col gap-4 tablet:flex-row">
      {/* 筛选栏 */}
      <aside className="w-full shrink-0 tablet:w-56">
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <h3 className="mb-3 text-sm font-semibold text-slate-700">筛选条件</h3>

          {/* 关键词 */}
          <input
            type="text"
            placeholder="搜索关键词..."
            value={keyword}
            onChange={(e) => { setKeyword(e.target.value); setPage(1); }}
            className="mb-3 w-full rounded-lg border border-slate-200 px-3 py-1.5 text-sm focus:border-primary-500 focus:outline-none"
          />

          {/* 内容类型 */}
          <select
            value={sourceType}
            onChange={(e) => { setSourceType(e.target.value); setPage(1); }}
            className="mb-3 w-full rounded-lg border border-slate-200 px-3 py-1.5 text-sm focus:border-primary-500 focus:outline-none"
          >
            <option value="">全部类型</option>
            <option value="news">新闻</option>
            <option value="blog">博客</option>
            <option value="video">视频</option>
            <option value="tutorial">教程</option>
          </select>

          {/* 情感 */}
          <select
            value={sentiment}
            onChange={(e) => { setSentiment(e.target.value); setPage(1); }}
            className="mb-3 w-full rounded-lg border border-slate-200 px-3 py-1.5 text-sm focus:border-primary-500 focus:outline-none"
          >
            <option value="">全部情感</option>
            <option value="positive">正面</option>
            <option value="negative">负面</option>
            <option value="neutral">中性</option>
          </select>

          {/* 排序 */}
          <div className="mb-3 flex gap-2">
            <button
              onClick={() => { setSort("published_at"); setPage(1); }}
              className={`flex-1 rounded-lg px-3 py-1.5 text-xs font-medium transition-colors ${
                sort === "published_at" ? "bg-primary-600 text-white" : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              按时间
            </button>
            <button
              onClick={() => { setSort("like_count"); setPage(1); }}
              className={`flex-1 rounded-lg px-3 py-1.5 text-xs font-medium transition-colors ${
                sort === "like_count" ? "bg-primary-600 text-white" : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              按热度
            </button>
          </div>

          {/* 标签 */}
          {tags.length > 0 && (
            <div>
              <p className="mb-2 text-xs font-medium text-slate-500">标签</p>
              <div className="flex flex-wrap gap-1.5">
                {tags.slice(0, 20).map((t) => (
                  <button
                    key={t.id}
                    onClick={() => toggleTag(t.name)}
                    className={`rounded-full px-2.5 py-0.5 text-xs transition-colors ${
                      selectedTags.includes(t.name)
                        ? "bg-primary-600 text-white"
                        : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                    }`}
                  >
                    {t.name}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </aside>

      {/* 内容区 */}
      <div className="flex-1">
        {loading && <LoadingSpinner />}
        {error && <ErrorMessage message={error} />}
        {!loading && !error && articles.length === 0 && <EmptyState message="暂无资讯" />}

        <div className="grid gap-4 mobile:grid-cols-1 tablet:grid-cols-2 desktop:grid-cols-3">
          {articles.map((article) => (
            <article
              key={article.id}
              className="flex flex-col rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition-shadow hover:shadow-md"
            >
              {/* 标题 */}
              <a
                href={article.url}
                target="_blank"
                rel="noopener noreferrer"
                className="mb-2 text-sm font-semibold text-slate-900 hover:text-primary-600 line-clamp-2"
              >
                {article.title}
              </a>

              {/* 摘要 */}
              {article.summary && (
                <p className="mb-3 text-xs text-slate-500 line-clamp-3">{article.summary}</p>
              )}

              {/* 标签 */}
              {article.tags?.length > 0 && (
                <div className="mb-3 flex flex-wrap gap-1">
                  {article.tags.slice(0, 3).map((t) => (
                    <TagBadge key={t} name={t} />
                  ))}
                </div>
              )}

              {/* 底部信息 */}
              <div className="mt-auto flex items-center justify-between text-xs text-slate-400">
                <span>{article.source}</span>
                <span>{article.published_at ? dayjs(article.published_at).format("MM-DD") : ""}</span>
              </div>
            </article>
          ))}
        </div>

        <Pagination page={page} total={total} pageSize={PAGE_SIZE} onPageChange={setPage} />
      </div>
    </div>
  );
}
