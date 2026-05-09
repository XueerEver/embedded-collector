import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { getManufacturers } from "@/api/manufacturers";
import type { Manufacturer } from "@/types";
import { LoadingSpinner, EmptyState, ErrorMessage } from "@/components/common/StatusComponents";
import Pagination from "@/components/common/Pagination";

const PAGE_SIZE = 20;

export default function ManufacturerListPage() {
  const [manufacturers, setManufacturers] = useState<Manufacturer[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [keyword, setKeyword] = useState("");

  useEffect(() => {
    setLoading(true);
    setError("");
    getManufacturers({ page, page_size: PAGE_SIZE, keyword: keyword || undefined })
      .then((d) => {
        setManufacturers(d.items);
        setTotal(d.total);
      })
      .catch(() => setError("加载厂商列表失败"))
      .finally(() => setLoading(false));
  }, [page, keyword]);

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-xl font-bold text-slate-900">厂商目录</h1>
        <input
          type="text"
          placeholder="搜索厂商..."
          value={keyword}
          onChange={(e) => { setKeyword(e.target.value); setPage(1); }}
          className="w-60 rounded-lg border border-slate-200 px-3 py-1.5 text-sm focus:border-primary-500 focus:outline-none"
        />
      </div>

      {loading && <LoadingSpinner />}
      {error && <ErrorMessage message={error} />}
      {!loading && !error && manufacturers.length === 0 && <EmptyState message="暂无厂商数据" />}

      <div className="grid gap-4 mobile:grid-cols-1 tablet:grid-cols-2 desktop:grid-cols-3">
        {manufacturers.map((m) => (
          <Link
            key={m.id}
            to={`/manufacturers/${m.id}`}
            className="flex items-start gap-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition-all hover:border-primary-300 hover:shadow-md"
          >
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-lg bg-slate-100 text-xl font-bold text-slate-400">
              {m.short_name?.[0] || m.name[0]}
            </div>
            <div className="min-w-0 flex-1">
              <h3 className="text-sm font-semibold text-slate-900">{m.short_name || m.name}</h3>
              <p className="mt-0.5 truncate text-xs text-slate-500">{m.name}</p>
              <div className="mt-2 flex flex-wrap items-center gap-2 text-xs text-slate-400">
                {m.country && <span>{m.country}</span>}
                {m.category && <span className="rounded-full bg-slate-100 px-2 py-0.5">{m.category}</span>}
              </div>
            </div>
          </Link>
        ))}
      </div>

      <Pagination page={page} total={total} pageSize={PAGE_SIZE} onPageChange={setPage} />
    </div>
  );
}
