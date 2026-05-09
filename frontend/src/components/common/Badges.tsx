/** 标签徽章 */
export function TagBadge({ name, color }: { name: string; color?: string }) {
  return (
    <span
      className="inline-flex items-center rounded-full bg-primary-50 px-2.5 py-0.5 text-xs font-medium text-primary-700"
      style={color ? { backgroundColor: `${color}20`, color } : undefined}
    >
      {name}
    </span>
  );
}

/** 资料丰富度等级徽章 (S/A/B/C/D) */
const gradeConfig: Record<string, { bg: string; text: string; label: string }> = {
  S: { bg: "bg-purple-50", text: "text-purple-700", label: "S" },
  A: { bg: "bg-green-50", text: "text-green-700", label: "A" },
  B: { bg: "bg-blue-50", text: "text-blue-700", label: "B" },
  C: { bg: "bg-orange-50", text: "text-orange-700", label: "C" },
  D: { bg: "bg-red-50", text: "text-red-700", label: "D" },
};

export function GradeBadge({ grade }: { grade?: string }) {
  if (!grade) return null;
  const config = gradeConfig[grade] || gradeConfig.D;
  return (
    <span className={`inline-flex items-center rounded px-2 py-0.5 text-xs font-bold ${config.bg} ${config.text}`}>
      {config.label}
    </span>
  );
}

/** 产品状态徽章 */
const statusConfig: Record<string, { text: string; cls: string }> = {
  active: { text: "量产", cls: "bg-green-100 text-green-800" },
  eol: { text: "停产", cls: "bg-red-100 text-red-800" },
  preview: { text: "预发布", cls: "bg-blue-100 text-blue-800" },
};

export function StatusBadge({ status }: { status?: string }) {
  if (!status) return null;
  const config = statusConfig[status] || { text: status, cls: "bg-slate-100 text-slate-700" };
  return (
    <span className={`inline-flex items-center rounded px-2 py-0.5 text-xs font-medium ${config.cls}`}>
      {config.text}
    </span>
  );
}
