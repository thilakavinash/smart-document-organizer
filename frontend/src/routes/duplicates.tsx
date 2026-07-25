import { createFileRoute } from "@tanstack/react-router";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Trash2, Check } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import { toast } from "sonner";
import { api, asArray, type DocumentRecord } from "@/lib/api";

export const Route = createFileRoute("/duplicates")({
  head: () => ({ meta: [{ title: "Duplicates — Smart Document Organizer" }] }),
  component: DuplicatesPage,
});

interface Pair {
  original: DocumentRecord;
  duplicate: DocumentRecord;
  similarity: number;
}

function DuplicatesPage() {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({
    queryKey: ["duplicates"],
    queryFn: () => api.duplicates(),
  });
  const pairs = asArray<Pair>(data as never);

  const remove = async (id: string | number) => {
    try {
      await api.deleteDocument(id);
      toast.success("Duplicate removed");
      qc.invalidateQueries({ queryKey: ["duplicates"] });
      qc.invalidateQueries({ queryKey: ["documents"] });
      qc.invalidateQueries({ queryKey: ["dashboard"] });
      qc.invalidateQueries({ queryKey: ["analytics"] });
    } catch (e) {
      toast.error((e as Error).message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Duplicates</h1>
        <p className="text-sm text-muted-foreground">
          Files detected as duplicates by hash and similarity.
        </p>
      </div>

      {isLoading && <Skeleton className="h-48" />}
      {!isLoading && pairs.length === 0 && (
        <Card>
          <CardContent className="py-12 text-center text-muted-foreground">
            No duplicates found.
          </CardContent>
        </Card>
      )}

      <div className="grid gap-4">
        {pairs.map((p, i) => (
          <Card key={i}>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle className="text-base">Duplicate Pair</CardTitle>
              <Badge variant="secondary">
                {Math.round((p.similarity <= 1 ? p.similarity * 100 : p.similarity) || 0)}% similar
              </Badge>
            </CardHeader>
            <CardContent>
              <div className="grid gap-4 md:grid-cols-2">
                <div className="rounded-lg border bg-emerald-500/5 p-4">
                  <div className="mb-2 flex items-center gap-2 text-sm font-medium text-emerald-700 dark:text-emerald-400">
                    <Check className="h-4 w-4" /> Original
                  </div>
                  <p className="truncate text-sm font-medium">
                    {p.original?.organized_filename || p.original?.new_filename || p.original?.file_name || p.original?.original_filename}
                  </p>
                  <p className="mt-1 text-xs text-muted-foreground">
                    {p.original?.document_type} · { p.original?.person_name || p.original?.organization || p.original?.bank_name || "—"}
                  </p>
                </div>
                <div className="rounded-lg border bg-red-500/5 p-4">
                  <div className="mb-2 flex items-center gap-2 text-sm font-medium text-red-700 dark:text-red-400">
                    Duplicate
                  </div>
                  <p className="truncate text-sm font-medium">
                    {p.duplicate?.organized_filename || p.duplicate?.new_filename || p.duplicate?.file_name || p.duplicate?.original_filename}
                  </p>
                  <p className="mt-1 text-xs text-muted-foreground">
                    {p.duplicate?.document_type} · {p.duplicate?.person_name || p.duplicate?.organization || p.duplicate?.bank_name || "—"}
                  </p>
                  <Button
                    size="sm"
                    variant="destructive"
                    className="mt-3"
                    onClick={() => remove(p.duplicate.id)}
                  >
                    <Trash2 className="h-4 w-4" /> Delete duplicate
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
