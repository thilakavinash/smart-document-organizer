import { createFileRoute } from "@tanstack/react-router";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import {
  Download,
  ExternalLink,
  RefreshCw,
  Trash2,
  Wand2,
  Search as SearchIcon,
  FileSpreadsheet,
  FileText,
  Archive,
  FolderDown,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { toast } from "sonner";
import { api, asArray, type DocumentRecord } from "@/lib/api";
import { ConfidenceBadge } from "@/components/ConfidenceBadge";

export const Route = createFileRoute("/documents")({
  head: () => ({
    meta: [
      { title: "Documents — Smart Document Organizer" },
      { name: "description", content: "Browse and manage organized documents." },
    ],
  }),
  component: DocumentsPage,
});

const PAGE_SIZE = 20;

function DocumentsPage() {
  const qc = useQueryClient();
  const [search, setSearch] = useState("");
  const [type, setType] = useState<string>("all");
  const [dup, setDup] = useState<string>("all");
  const [page, setPage] = useState(1);

  const { data, isLoading, error } = useQuery({
    queryKey: ["documents"],
    queryFn: () => api.documents({ page_size: 1000 }),
  });

  const all = useMemo(() => asArray<DocumentRecord>(data as never), [data]);

  const types = useMemo(() => {
    const set = new Set<string>();
    all.forEach((d) => d.document_type && set.add(d.document_type));
    return Array.from(set);
  }, [all]);

  const filtered = useMemo(() => {
    return all.filter((d) => {
      if (type !== "all" && d.document_type !== type) return false;
      if (dup === "yes" && !d.is_duplicate) return false;
      if (dup === "no" && d.is_duplicate) return false;
      if (search) {
        const q = search.toLowerCase();
        const hay = [
          d.file_name,
          d.original_filename,
          d.organized_filename,
          d.person_name,
          d.id_number,
          d.document_type,
          d.organization,
          d.bank_name,
          d.aadhaar_number,
          d.pan_number,
          d.passport_number,
          d.account_number,
          d.bill_number,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [all, type, dup, search]);

  const pageCount = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const slice = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  const onDelete = async (id: string | number) => {
    try {
      await api.deleteDocument(id);
      toast.success("Document deleted");
      qc.invalidateQueries({ queryKey: ["documents"] });
      qc.invalidateQueries({ queryKey: ["dashboard"] });
    } catch (e) {
      toast.error((e as Error).message);
    }
  };

  const onRescan = async (id: string | number) => {
    try {
      await api.rescan(id);
      toast.success("Rescan started");
      qc.invalidateQueries();
    } catch (e) {
      toast.error((e as Error).message);
    }
  };

  const onReclassify = async (id: string | number) => {
    try {
      await api.reclassify(id);
      toast.success("Reclassification queued");
      qc.invalidateQueries();
    } catch (e) {
      toast.error((e as Error).message);
    }
  };

  const onResetAll = async () => {
    try {
      await api.reset();
      toast.success("Database reset");
      qc.invalidateQueries();
    } catch (e) {
      toast.error((e as Error).message);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Documents</h1>
          <p className="text-sm text-muted-foreground">
            {filtered.length} of {(data as { total?: number })?.total ?? all.length} documents
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="outline" asChild>
            <a href={api.downloadUrl({ format: "zip" })} target="_blank" rel="noreferrer">
              <Archive className="h-4 w-4" /> Organized ZIP
            </a>
          </Button>
          <Button variant="outline" asChild>
            <a href={api.downloadUrl({ format: "csv" })} target="_blank" rel="noreferrer">
              <FileText className="h-4 w-4" /> CSV
            </a>
          </Button>
          <Button variant="outline" asChild>
            <a href={api.downloadUrl({ format: "excel" })} target="_blank" rel="noreferrer">
              <FileSpreadsheet className="h-4 w-4" /> Excel
            </a>
          </Button>
          <AlertDialog>
            <AlertDialogTrigger asChild>
              <Button variant="destructive">
                <Trash2 className="h-4 w-4" /> Reset DB
              </Button>
            </AlertDialogTrigger>
            <AlertDialogContent>
              <AlertDialogHeader>
                <AlertDialogTitle>Reset entire database?</AlertDialogTitle>
                <AlertDialogDescription>
                  This deletes all documents and metadata. This cannot be undone.
                </AlertDialogDescription>
              </AlertDialogHeader>
              <AlertDialogFooter>
                <AlertDialogCancel>Cancel</AlertDialogCancel>
                <AlertDialogAction onClick={onResetAll}>Reset</AlertDialogAction>
              </AlertDialogFooter>
            </AlertDialogContent>
          </AlertDialog>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Filters</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-3 md:grid-cols-4">
            <div className="relative">
              <SearchIcon className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                placeholder="Search file, person, ID…"
                value={search}
                onChange={(e) => {
                  setSearch(e.target.value);
                  setPage(1);
                }}
                className="pl-9"
              />
            </div>
            <Select
              value={type}
              onValueChange={(v) => {
                setType(v);
                setPage(1);
              }}
            >
              <SelectTrigger>
                <SelectValue placeholder="Document Type" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All types</SelectItem>
                {types.map((t) => (
                  <SelectItem key={t} value={t}>
                    {t}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            {type !== "all" && (
              <Button variant="outline" asChild>
                <a href={api.downloadByTypeUrl(type)} target="_blank" rel="noreferrer">
                  <FolderDown className="h-4 w-4" /> Download {type} ZIP
                </a>
              </Button>
            )}
            <Select
              value={dup}
              onValueChange={(v) => {
                setDup(v);
                setPage(1);
              }}
            >
              <SelectTrigger>
                <SelectValue placeholder="Duplicate" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All</SelectItem>
                <SelectItem value="yes">Duplicates only</SelectItem>
                <SelectItem value="no">Originals only</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="pt-6">
          {error && (
            <p className="mb-3 text-sm text-red-600">Error: {(error as Error).message}</p>
          )}
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>File Name</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Person</TableHead>
                  <TableHead>ID Number</TableHead>
                  <TableHead>Confidence</TableHead>
                  <TableHead>Duplicate</TableHead>
                  <TableHead>Date</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {isLoading &&
                  Array.from({ length: 6 }).map((_, i) => (
                    <TableRow key={i}>
                      <TableCell colSpan={8}>
                        <Skeleton className="h-6" />
                      </TableCell>
                    </TableRow>
                  ))}
                {!isLoading && slice.length === 0 && (
                  <TableRow>
                    <TableCell colSpan={8} className="text-center text-muted-foreground">
                      No documents.
                    </TableCell>
                  </TableRow>
                )}
                {slice.map((d) => (
                  <TableRow key={d.id}>
                    <TableCell className="max-w-[260px] truncate font-medium">
                      {d.organized_filename || d.new_filename || d.file_name || d.original_filename}
                    </TableCell>
                    <TableCell>{d.document_type ?? "—"}</TableCell>
                    <TableCell>{d.person_name ||d.organization ||d.bank_name ||"—"}</TableCell>
                    <TableCell className="font-mono text-xs">{d.id_number ||d.aadhaar_number ||d.pan_number ||d.passport_number ||d.account_number ||d.bill_number ||"—"}</TableCell>
                    <TableCell>
                      <ConfidenceBadge value={d.confidence ??  d.confidence_score ??  0} />
                    </TableCell>
                    <TableCell>
                      {d.is_duplicate ? (
                        <Badge variant="destructive">Duplicate</Badge>
                      ) : (
                        <Badge variant="secondary">Original</Badge>
                      )}
                    </TableCell>
                    <TableCell className="text-muted-foreground">
                      {(d.upload_date || d.created_at || "").slice(0, 10)}
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex justify-end gap-1">
                        <Button asChild variant="ghost" size="icon" title="Open">
                          <a href={api.fileUrl(d.id)} target="_blank" rel="noreferrer">
                            <ExternalLink className="h-4 w-4" />
                          </a>
                        </Button>
                        <Button asChild variant="ghost" size="icon" title="Download">
                          <a href={api.fileUrl(d.id, true)} target="_blank" rel="noreferrer">
                            <Download className="h-4 w-4" />
                          </a>
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          title="Reclassify"
                          onClick={() => onReclassify(d.id)}
                        >
                          <Wand2 className="h-4 w-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          title="Rescan"
                          onClick={() => onRescan(d.id)}
                        >
                          <RefreshCw className="h-4 w-4" />
                        </Button>
                        <AlertDialog>
                          <AlertDialogTrigger asChild>
                            <Button variant="ghost" size="icon" title="Delete">
                              <Trash2 className="h-4 w-4 text-red-600" />
                            </Button>
                          </AlertDialogTrigger>
                          <AlertDialogContent>
                            <AlertDialogHeader>
                              <AlertDialogTitle>Delete this document?</AlertDialogTitle>
                              <AlertDialogDescription>
                                {d.organized_filename || d.new_filename || d.file_name || d.original_filename} will be permanently removed.
                              </AlertDialogDescription>
                            </AlertDialogHeader>
                            <AlertDialogFooter>
                              <AlertDialogCancel>Cancel</AlertDialogCancel>
                              <AlertDialogAction onClick={() => onDelete(d.id)}>
                                Delete
                              </AlertDialogAction>
                            </AlertDialogFooter>
                          </AlertDialogContent>
                        </AlertDialog>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>

          {pageCount > 1 && (
            <div className="mt-4 flex items-center justify-between">
              <span className="text-sm text-muted-foreground">
                Page {page} of {pageCount}
              </span>
              <div className="flex gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  disabled={page === 1}
                  onClick={() => setPage((p) => p - 1)}
                >
                  Previous
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  disabled={page >= pageCount}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
