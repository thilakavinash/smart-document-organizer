import { createFileRoute, Link, useNavigate } from "@tanstack/react-router";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowLeft, Download, Trash2, Wand2 } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { ConfidenceBadge } from "@/components/ConfidenceBadge";

export const Route = createFileRoute("/documents/$id")({
  head: () => ({
    meta: [{ title: "Document Details — Smart Document Organizer" }],
  }),
  component: DocumentDetails,
});

function DocumentDetails() {
  const { id } = Route.useParams();
  const qc = useQueryClient();
  const navigate = useNavigate();
  const { data: doc, isLoading, error } = useQuery({
    queryKey: ["document", id],
    queryFn: () => api.document(id),
  });

  const onDelete = async () => {
    if (!confirm("Delete this document?")) return;
    try {
      await api.deleteDocument(id);
      toast.success("Deleted");
      qc.invalidateQueries();
      navigate({ to: "/documents" });
    } catch (e) {
      toast.error((e as Error).message);
    }
  };

  const onReclassify = async () => {
    try {
      await api.reclassify(id);
      toast.success("Reclassification queued");
      qc.invalidateQueries({ queryKey: ["document", id] });
    } catch (e) {
      toast.error((e as Error).message);
    }
  };

  if (isLoading) return <Skeleton className="h-96" />;
  if (error) return <p className="text-red-600">{(error as Error).message}</p>;
  if (!doc) return <p>Not found.</p>;

  const fields = doc.extracted_fields || doc.metadata || {};

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-3">
        <Button variant="ghost" asChild>
          <Link to="/documents">
            <ArrowLeft className="h-4 w-4" /> Back
          </Link>
        </Button>
        <div className="flex flex-wrap gap-2">
          <Button asChild variant="outline">
            <a href={doc.download_url || api.fileUrl(id, true)} target="_blank" rel="noreferrer">
              <Download className="h-4 w-4" /> Download
            </a>
          </Button>
          <Button variant="outline" onClick={onReclassify}>
            <Wand2 className="h-4 w-4" /> Reclassify
          </Button>
          <Button variant="destructive" onClick={onDelete}>
            <Trash2 className="h-4 w-4" /> Delete
          </Button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Preview</CardTitle>
          </CardHeader>
          <CardContent>
            {doc.preview_url ? (
              <img
                src={doc.preview_url}
                alt={doc.organized_filename || doc.new_filename || doc.original_filename || "preview"}
                className="max-h-[640px] w-full rounded-lg border object-contain"
              />
            ) : (
              <div className="grid h-80 place-items-center rounded-lg border border-dashed text-sm text-muted-foreground">
                No preview available
              </div>
            )}
          </CardContent>
        </Card>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Metadata</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              <Row label="Original" value={doc.original_filename} />
              <Row label="Organized" value={doc.organized_filename || doc.new_filename} />
              <Row label="Type" value={doc.document_type} />
              <Row label="Person" value={doc.person_name || doc.organization || doc.bank_name} />
              <Row label="ID Number" value={doc.id_number ||doc.aadhaar_number ||doc.pan_number ||doc.passport_number ||doc.account_number ||doc.bill_number} />
              <Row label="Bank" value={doc.bank_name} />
              <Row label="Organization" value={doc.organization} />
              <Row label="Address" value={doc.address} />
              <Row label="Folder" value={doc.folder || doc.folder_location} />
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">Confidence</span>
                <ConfidenceBadge value={doc.confidence ?? doc.confidence_score ?? 0} />
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">Duplicate</span>
                {doc.is_duplicate ? (
                  <Badge variant="destructive">Duplicate</Badge>
                ) : (
                  <Badge variant="secondary">Original</Badge>
                )}
              </div>

              {doc.is_duplicate && doc.duplicate_of_id && (
                <Row label="Duplicate Of" value={String(doc.duplicate_of_id)} />
                )}
            </CardContent>
          </Card>

          {Object.keys(fields).length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Extracted Fields</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-sm">
                {Object.entries(fields).map(([k, v]) => (
                  <Row key={k} label={k} value={String(v ?? "")} />
                ))}
              </CardContent>
            </Card>
          )}
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>OCR Text</CardTitle>
        </CardHeader>
        <CardContent>
          <pre className="max-h-96 overflow-auto whitespace-pre-wrap rounded-lg bg-muted/50 p-4 text-xs">
            {doc.ocr_text || doc.extracted_text || "No OCR text available."}
          </pre>
        </CardContent>
      </Card>
    </div>
  );
}

function Row({ label, value }: { label: string; value?: string | null }) {
  return (
    <div className="flex items-start justify-between gap-3">
      <span className="text-muted-foreground">{label}</span>
      <span className="max-w-[60%] truncate text-right font-medium">{value || "—"}</span>
    </div>
  );
}
