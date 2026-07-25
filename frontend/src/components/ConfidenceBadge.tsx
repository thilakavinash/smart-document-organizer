import { Badge } from "@/components/ui/badge";

export function ConfidenceBadge({ value }: { value?: number | null }) {
  if (value === undefined || value === null) return <Badge variant="secondary">—</Badge>;
  const pct = value <= 1 ? Math.round(value * 100) : Math.round(value);
  const cls =
    pct >= 85
      ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-400 border-emerald-500/30"
      : pct >= 60
        ? "bg-amber-500/15 text-amber-700 dark:text-amber-400 border-amber-500/30"
        : "bg-red-500/15 text-red-700 dark:text-red-400 border-red-500/30";
  return <Badge className={`border ${cls}`} variant="outline">{pct}%</Badge>;
}
