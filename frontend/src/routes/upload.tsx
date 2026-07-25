import { createFileRoute } from "@tanstack/react-router";
import { useCallback, useRef, useState } from "react";
import { Upload as UploadIcon, FileArchive, X, CheckCircle2, AlertCircle } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { useQueryClient } from "@tanstack/react-query";

export const Route = createFileRoute("/upload")({
  head: () => ({
    meta: [
      { title: "Upload — Smart Document Organizer" },
      { name: "description", content: "Upload ZIP archives or individual documents." },
    ],
  }),
  component: UploadPage,
});

const ACCEPTED = [".zip", ".pdf", ".jpg", ".jpeg", ".png", ".tif", ".tiff"];

type Status = "queued" | "uploading" | "done" | "error";
interface QueueItem {
  file: File;
  progress: number;
  status: Status;
  error?: string;
}

function formatBytes(b: number) {
  if (b < 1024) return `${b} B`;
  if (b < 1024 * 1024) return `${(b / 1024).toFixed(1)} KB`;
  if (b < 1024 * 1024 * 1024) return `${(b / 1024 / 1024).toFixed(1)} MB`;
  return `${(b / 1024 / 1024 / 1024).toFixed(2)} GB`;
}

function UploadPage() {
  const qc = useQueryClient();
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const [queue, setQueue] = useState<QueueItem[]>([]);
  const [overall, setOverall] = useState(0);
  const [current, setCurrent] = useState<{ name: string; index: number; total: number } | null>(
    null,
  );
  const [stats, setStats] = useState({ processed: 0, remaining: 0, unclassified: 0 });

  const validate = useCallback((files: File[]): File[] | null => {
    const hasZip = files.some((f) => f.name.toLowerCase().endsWith(".zip"));
    if (!hasZip && files.length > 5) {
      toast.error("Maximum 5 files allowed for non-ZIP uploads.");
      return null;
    }
    const invalid = files.find(
      (f) => !ACCEPTED.some((ext) => f.name.toLowerCase().endsWith(ext)),
    );
    if (invalid) {
      toast.error(`Unsupported file: ${invalid.name}`);
      return null;
    }
    return files;
  }, []);

  const handleFiles = (files: FileList | File[]) => {
    const list = validate(Array.from(files));
    if (!list) return;
    setQueue(list.map((f) => ({ file: f, progress: 0, status: "queued" })));
  };

  const startUpload = async () => {
    if (queue.length === 0) return;
    setOverall(0);
    setStats({ processed: 0, remaining: queue.length, unclassified: 0 });

    for (let i = 0; i < queue.length; i++) {
      const item = queue[i];
      setCurrent({ name: item.file.name, index: i + 1, total: queue.length });
      setQueue((q) => q.map((x, idx) => (idx === i ? { ...x, status: "uploading" } : x)));

      try {
        // Phase 1: upload (progress 0–10%)
        const uploadResult = (await api.upload([item.file], (pct) => {
          const fileProgress = pct * 0.1;
          setQueue((q) => q.map((x, idx) => (idx === i ? { ...x, progress: fileProgress } : x)));
          setOverall(Math.round(((i + pct / 1000) / queue.length) * 100));
        })) as { batch_id?: string }
        const batchId = uploadResult?.batch_id;
        if (!batchId) throw new Error("No batch_id in upload response");

        // Phase 2: trigger processing
        await api.process(batchId);

        // Phase 3: poll until done (progress 10–100%)
        await new Promise<void>((resolve, reject) => {
          const interval = setInterval(async () => {
            try {
              const job = await api.jobStatus(batchId);
              const total = job.total || 1;
              const done = job.processed + job.failed;
              const fileProgress = 10 + Math.round((done / total) * 90);

              setQueue((q) =>
                q.map((x, idx) => (idx === i ? { ...x, progress: fileProgress } : x)),
              );
              setOverall(Math.round(((i + done / total) / queue.length) * 100));
              setCurrent({
                name: job.current_file || item.file.name,
                index: i + 1,
                total: queue.length,
              });
              setStats({
                processed: job.processed,
                remaining: Math.max(0, total - done),
                unclassified: job.failed,
              });

              if (["completed", "done", "failed"].includes(job.status)) {
                clearInterval(interval);
                resolve();
              }
            } catch (err) {
              clearInterval(interval);
              reject(err);
            }
          }, 1500);
        });

        setQueue((q) =>
          q.map((x, idx) => (idx === i ? { ...x, status: "done", progress: 100 } : x)),
        );
      } catch (e) {
        const msg = (e as Error).message;
        setQueue((q) =>
          q.map((x, idx) => (idx === i ? { ...x, status: "error", error: msg } : x)),
        );
        toast.error(`Failed: ${item.file.name} — ${msg}`);
      }
    }

    setCurrent(null);
    setOverall(100);
    toast.success("Upload complete");
    qc.invalidateQueries();
  };
  const clear = () => {
    setQueue([]);
    setOverall(0);
    setCurrent(null);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Upload Documents</h1>
        <p className="text-sm text-muted-foreground">
          Drop a ZIP archive (unlimited files) or up to 5 individual documents.
        </p>
      </div>

      <Card>
        <CardContent className="pt-6">
          <div
            onDragOver={(e) => {
              e.preventDefault();
              setDragging(true);
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDragging(false);
              handleFiles(e.dataTransfer.files);
            }}
            onClick={() => inputRef.current?.click()}
            className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed p-12 text-center transition-colors ${
              dragging ? "border-blue-500 bg-blue-500/5" : "border-border hover:bg-muted/40"
            }`}
          >
            <div className="grid h-14 w-14 place-items-center rounded-full bg-blue-500/10 text-blue-600">
              <UploadIcon className="h-7 w-7" />
            </div>
            <p className="mt-4 text-base font-medium">Drag & drop files here</p>
            <p className="mt-1 text-sm text-muted-foreground">
              ZIP, PDF, JPG, JPEG, PNG, TIFF — max 5 files unless ZIP
            </p>
            <input
              ref={inputRef}
              type="file"
              multiple
              accept={ACCEPTED.join(",")}
              className="hidden"
              onChange={(e) => e.target.files && handleFiles(e.target.files)}
            />
          </div>
        </CardContent>
      </Card>

      {queue.length > 0 && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0">
            <CardTitle className="text-base">
              {queue.length} file{queue.length > 1 ? "s" : ""} queued
            </CardTitle>
            <div className="flex gap-2">
              <Button variant="outline" size="sm" onClick={clear}>
                Clear
              </Button>
              <Button size="sm" onClick={startUpload} disabled={!!current}>
                {current ? "Uploading…" : "Start Upload"}
              </Button>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <div className="mb-2 flex justify-between text-xs text-muted-foreground">
                <span>Overall progress</span>
                <span>{overall}%</span>
              </div>
              <Progress value={overall} />
            </div>

            {current && (
              <div className="rounded-lg border bg-muted/40 p-4 text-sm">
                <div className="font-medium">
                  Processing: {current.index} / {current.total}
                </div>
                <div className="mt-1 truncate text-muted-foreground">
                  Current File: {current.name}
                </div>
                <div className="mt-3 grid grid-cols-3 gap-3 text-center text-xs">
                  <div className="rounded bg-background p-2">
                    <div className="text-muted-foreground">Processed</div>
                    <div className="text-lg font-semibold">{stats.processed}</div>
                  </div>
                  <div className="rounded bg-background p-2">
                    <div className="text-muted-foreground">Remaining</div>
                    <div className="text-lg font-semibold">{stats.remaining}</div>
                  </div>
                  <div className="rounded bg-background p-2">
                    <div className="text-muted-foreground">Unclassified</div>
                    <div className="text-lg font-semibold">{stats.unclassified}</div>
                  </div>
                </div>
              </div>
            )}

            <div className="space-y-2">
              {queue.map((q, i) => (
                <div
                  key={i}
                  className="flex items-center gap-3 rounded-lg border bg-background p-3"
                >
                  <FileArchive className="h-5 w-5 shrink-0 text-muted-foreground" />
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between gap-2">
                      <span className="truncate text-sm font-medium">{q.file.name}</span>
                      <span className="text-xs text-muted-foreground">
                        {formatBytes(q.file.size)}
                      </span>
                    </div>
                    <Progress value={q.progress} className="mt-2 h-1.5" />
                    {q.error && (
                      <p className="mt-1 text-xs text-red-600">{q.error}</p>
                    )}
                  </div>
                  <Badge
                    variant={
                      q.status === "done"
                        ? "default"
                        : q.status === "error"
                          ? "destructive"
                          : "secondary"
                    }
                    className="shrink-0"
                  >
                    {q.status === "done" && <CheckCircle2 className="mr-1 h-3 w-3" />}
                    {q.status === "error" && <AlertCircle className="mr-1 h-3 w-3" />}
                    {q.status}
                  </Badge>
                  {q.status === "queued" && (
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => setQueue((s) => s.filter((_, idx) => idx !== i))}
                    >
                      <X className="h-4 w-4" />
                    </Button>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
