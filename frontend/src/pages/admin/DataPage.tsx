/// 数据管理页（占位）
export default function DataPage() {
  return (
    <div>
      <h1 className="mb-6 text-xl font-bold text-slate-900">数据管理</h1>
      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <p className="text-sm text-slate-500">
          数据管理功能（厂商/产品/标签的增删改查）将在后续版本实现。
          目前可通过 <a href="/api/v1/docs" target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline">API 文档</a> 直接操作数据。
        </p>
      </div>
    </div>
  );
}
