import { createFileRoute } from "@tanstack/react-router";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Trash2, Wand2, RefreshCw } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { toast } from "sonner";
import { api, asArray, type DocumentRecord } from "@/lib/api";
import { ConfidenceBadge } from "@/components/ConfidenceBadge";

export const Route = createFileRoute("/unclassified")({
  head: () => ({
    meta: [{ title: "Unclassified — Smart Document Organizer" }],
  }),
  component: UnclassifiedPage,
});

function UnclassifiedPage() {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({
    queryKey: ["unclassified"],
    queryFn: () => api.unclassified(),
  });
  const items = asArray<DocumentRecord>(data as never);

  const act = async (fn: () => Promise<unknown>, msg: string) => {
    try {
      await fn();
      toast.success(msg);
      qc.invalidateQueries({ queryKey: ["unclassified"] });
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
        <h1 className="text-2xl font-bold tracking-tight">Unclassified</h1>
        <p className="text-sm text-muted-foreground">
          Documents the classifier couldn't confidently label.
        </p>
      </div>

      {isLoading && <Skeleton className="h-48" />}

      {!isLoading && items.length === 0 && (
        <Card>
          <CardContent className="py-12 text-center text-muted-foreground">
            All documents are classified. 🎉
          </CardContent>
        </Card>
      )}

      <div className="grid gap-4 md:grid-cols-2">
        {items.map((d) => (
          <Card key={d.id}>
            <CardHeader className="flex flex-row items-start justify-between gap-2">
              <CardTitle className="truncate text-base">
                {d.organized_filename || d.new_filename || d.file_name || d.original_filename}
              </CardTitle>
              <ConfidenceBadge value={d.confidence ?? d.confidence_score ?? 0} />
            </CardHeader>
            <CardContent className="space-y-3">
              {d.preview_url && (
                <img
                  src={d.preview_url}
                  alt=""
                  className="max-h-48 w-full rounded-md border object-contain"
                />
              )}
              <pre className="max-h-40 overflow-auto rounded bg-muted/50 p-3 text-xs whitespace-pre-wrap">
                {(d.ocr_text || d.extracted_text || "").slice(0, 800) || "No OCR text."}
              </pre>
              <div className="flex flex-wrap gap-2">
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => act(() => api.reclassify(d.id), "Reclassify queued")}
                >
                  <Wand2 className="h-4 w-4" /> Reclassify
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => act(() => api.rescan(d.id), "Rescan started")}
                >
                  <RefreshCw className="h-4 w-4" /> Rescan
                </Button>
                <Button
                  size="sm"
                  variant="destructive"
                  onClick={() => {
                    if (confirm("Delete this document?"))
                      act(() => api.deleteDocument(d.id), "Deleted");
                  }}
                >
                  <Trash2 className="h-4 w-4" /> Delete
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
