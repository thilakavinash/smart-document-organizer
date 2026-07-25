import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Legend,
} from "recharts";
import {
  FileText,
  Copy,
  FileQuestion,
  Layers,
  Gauge,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { api, type DashboardStats } from "@/lib/api";
import { ConfidenceBadge } from "@/components/ConfidenceBadge";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Dashboard — Smart Document Organizer" },
      { name: "description", content: "Overview of your document processing pipeline." },
    ],
  }),
  component: DashboardPage,
});

const CHART_COLORS = ["#2563eb", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#06b6d4"];

function StatCard({
  label,
  value,
  icon: Icon,
  hint,
}: {
  label: string;
  value: string | number;
  icon: typeof FileText;
  hint?: string;
}) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">{label}</CardTitle>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{value}</div>
        {hint && <p className="mt-1 text-xs text-muted-foreground">{hint}</p>}
      </CardContent>
    </Card>
  );
}

function DashboardPage() {
  const { data, isLoading, error } = useQuery<DashboardStats>({
    queryKey: ["dashboard"],
    queryFn: () => api.dashboard(),
    refetchInterval: 10000,
  });

  const stats = data ?? {};
  const docTypes = stats.document_types ?? [];
  const categories = stats.categories ?? [];
  const accuracy = stats.accuracy_series ?? [];
  const uploads = stats.upload_history ?? [];
  const recent = stats.recent_documents ?? [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-sm text-muted-foreground">
          AI-powered OCR and document classification system.
        </p>
      </div>

      {error && (
        <Card className="border-red-500/40 bg-red-500/5">
          <CardContent className="pt-6 text-sm text-red-600 dark:text-red-400">
            Could not reach API: {(error as Error).message}. Set <code>VITE_API_URL</code> to your
            FastAPI backend URL.
          </CardContent>
        </Card>
      )}

      <div className="grid gap-4">
        {isLoading
          ? Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-28" />)
          : (
            <>
              <StatCard label="Total Documents" value={stats.total_documents ?? 0} icon={FileText} />
              <StatCard label="Duplicates" value={stats.duplicates ?? 0} icon={Copy} />
              <StatCard label="Unclassified" value={stats.unclassified ?? 0} icon={FileQuestion} />
              <StatCard label="Types Found" value={stats.types_found ?? 0} icon={Layers} />
              <StatCard
                label="Accuracy"
                value={`${Math.round((stats.accuracy ?? 0) <= 1 ? (stats.accuracy ?? 0) * 100 : (stats.accuracy ?? 0))}%`}
                icon={Gauge}
              />
            </>
          )}
      </div>

        <Card>
            <CardHeader>
              <CardTitle>By Category</CardTitle>
            </CardHeader>
            <CardContent className="h-96">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={[...categories].sort((a, b) => b.count - a.count)}
                  margin={{ top: 4, right: 8, left: 0, bottom: 60 }}
                >
                  <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                  <XAxis
                    dataKey="name"
                    tick={{ fontSize: 11 }}
                    angle={-35}
                    textAnchor="end"
                    interval={0}
                  />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                    {[...categories]
                      .sort((a, b) => b.count - a.count)
                      .map((_, i) => (
                        <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                      ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

        <Card>
          <CardHeader>
            <CardTitle>Classification Accuracy</CardTitle>
          </CardHeader>
          <CardContent className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={accuracy}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Line type="monotone" dataKey="value" stroke="#10b981" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Upload History</CardTitle>
          </CardHeader>
          <CardContent className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={uploads}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#8b5cf6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>


      <Card>
        <CardHeader>
          <CardTitle>Recent Documents</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>File Name</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Person</TableHead>
                  <TableHead>Confidence</TableHead>
                  <TableHead>Date</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {recent.length === 0 && (
                  <TableRow>
                    <TableCell colSpan={5} className="text-center text-muted-foreground">
                      No recent documents.
                    </TableCell>
                  </TableRow>
                )}
                {recent.map((d) => (
                  <TableRow key={d.id}>
                    <TableCell className="font-medium">
                      {d.organized_filename || d.new_filename || d.file_name || d.original_filename}
                    </TableCell>
                    <TableCell>{d.document_type ?? "—"}</TableCell>
                    <TableCell>{d.person_name || d.organization || d.bank_name || "—"}</TableCell>
                    <TableCell>
                      <ConfidenceBadge value={d.confidence ?? d.confidence_score ?? 0} />
                    </TableCell>
                    <TableCell className="text-muted-foreground">
                      {(d.upload_date || d.created_at || "").slice(0, 19).replace("T", " ")}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
