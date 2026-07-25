// API client for Smart Document Organizer FastAPI backend
// Configure VITE_API_URL in your environment, defaults to http://localhost:8000

export const API_BASE: string =
  (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, "") ||
  "http://localhost:8000";

export interface DocumentRecord {
  id: string | number;
  file_name?: string;
  original_filename?: string;
  organized_filename?: string;
  document_type?: string;
  category?: string;
  person_name?: string;
  id_number?: string;
  confidence?: number;
  ocr_confidence?: number;
  is_duplicate?: boolean;
  duplicate_of?: string | number | null;
  similarity?: number;
  upload_date?: string;
  created_at?: string;
  folder?: string;
  ocr_text?: string;
  metadata?: Record<string, unknown>;
  extracted_fields?: Record<string, unknown>;
  preview_url?: string;
  download_url?: string;
  new_filename?: string;
  aadhaar_number?: string;
  pan_number?: string;
  passport_number?: string;
  account_number?: string;
  bill_number?: string;
  bank_name?: string;
  organization?: string;
  address?: string;
  folder_location?: string;
  extracted_text?: string;
  confidence_score?: number;
  duplicate_of_id?: number | null;
  processed_date?: string;
}

export interface DashboardStats {
  total_documents?: number;
  duplicates?: number;
  unclassified?: number;
  types_found?: number;
  accuracy?: number;
  processing_time?: number;
  document_types?: Array<{ name: string; count: number }>;
  categories?: Array<{ name: string; count: number }>;
  accuracy_series?: Array<{ name: string; value: number }>;
  upload_history?: Array<{ date: string; count: number }>;
  processing_trend?: Array<{ date: string; value: number }>;
  recent_documents?: DocumentRecord[];
}

export interface AnalyticsData {
  accuracy?: number;
  ocr_confidence?: number;
  unclassified_percent?: number;
  duplicate_percent?: number;
  top_types?: Array<{ name: string; count: number }>;
  monthly_uploads?: Array<{ month: string; count: number }>;
  classification_distribution?: Array<{ name: string; count: number }>;
  confidence_distribution?: Array<{ bucket: string; count: number }>;
}

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let msg = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      msg = body.detail || body.message || JSON.stringify(body);
    } catch {
      /* ignore */
    }
    throw new Error(msg);
  }
  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) return res.json() as Promise<T>;
  return (await res.text()) as unknown as T;
}

function qs(params: Record<string, unknown> = {}): string {
  const u = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v === undefined || v === null || v === "") return;
    u.append(k, String(v));
  });
  const s = u.toString();
  return s ? `?${s}` : "";
}

function normalizeDocument(doc: DocumentRecord): DocumentRecord {
  return {
    ...doc,

    file_name: doc.file_name ?? doc.original_filename,

    organized_filename:
      doc.organized_filename ??
      doc.new_filename ??
      doc.original_filename,

    folder:
      doc.folder ?? doc.folder_location,

    confidence:
      doc.confidence ?? doc.confidence_score,

    ocr_text:
      doc.ocr_text ?? doc.extracted_text,

    id_number:
      doc.id_number ??
      doc.aadhaar_number ??
      doc.pan_number ??
      doc.passport_number ??
      doc.account_number ??
      doc.bill_number,

    preview_url:
      doc.preview_url ??
      `${API_BASE}/api/documents/${doc.id}/file`,

    download_url:
      doc.download_url ??
      `${API_BASE}/api/documents/${doc.id}/file?download=true`,
  };
}

export const api = {
  base: API_BASE,
  dashboard: () => fetch(`${API_BASE}/api/dashboard`).then((r) => handle<DashboardStats>(r)),
  documents: async (params: Record<string, unknown> = {}) => {
  const data = await fetch(
    `${API_BASE}/api/documents${qs(params)}`
  ).then((r) =>
    handle<{ items: DocumentRecord[]; total: number } | DocumentRecord[]>(r)
  );

  if (Array.isArray(data)) {
    return data.map(normalizeDocument);
  }

  return {
    ...data,
    items: data.items.map(normalizeDocument),
  };
},
  document: async (id: string | number) => {
  const data = await fetch(
    `${API_BASE}/api/documents/${id}`
  ).then((r) => handle<DocumentRecord>(r));

  return normalizeDocument(data);
},
  search: async (params: Record<string, unknown>) => {
    const data = await fetch(
      `${API_BASE}/api/search${qs(params)}`
    ).then((r) =>
      handle<{ items: DocumentRecord[] } | DocumentRecord[]>(r)
    );

    if (Array.isArray(data)) {
      return data.map(normalizeDocument);
    }

    return {
      ...data,
      items: data.items.map(normalizeDocument),
    };
  },
  unclassified: async () => {
    const data = await fetch(
      `${API_BASE}/api/unclassified`
    ).then((r) =>
     handle<{ items: DocumentRecord[] } | DocumentRecord[]>(r)
    );

    if (Array.isArray(data)) {
      return data.map(normalizeDocument);
    }

    return {
      ...data,
      items: data.items.map(normalizeDocument),
    };
  },
  duplicates: async () => {
    const data = await fetch(`${API_BASE}/api/duplicates`).then((r) =>
      handle<
        | {
            items: Array<{
              original: DocumentRecord;
              duplicate: DocumentRecord;
              similarity: number;
            }>;
          }
        | Array<{
            original: DocumentRecord;
            duplicate: DocumentRecord;
            similarity: number;
          }>
      >(r)
    );

    if (Array.isArray(data)) {
      return data.map((pair) => ({
        ...pair,
        original: normalizeDocument(pair.original),
        duplicate: normalizeDocument(pair.duplicate),
      }));
    }

    return {
      ...data,
      items: data.items.map((pair) => ({
        ...pair,
        original: normalizeDocument(pair.original),
        duplicate: normalizeDocument(pair.duplicate),
      })),
    };
  },
  analytics: () => fetch(`${API_BASE}/api/analytics`).then((r) => handle<AnalyticsData>(r)),
  upload: (
    files: File[],
    onProgress?: (pct: number, loaded: number, total: number) => void,
  ): Promise<unknown> => {
    return new Promise((resolve, reject) => {
      const fd = new FormData();
      files.forEach((f) => fd.append("files", f, f.name));
      const xhr = new XMLHttpRequest();
      xhr.open("POST", `${API_BASE}/api/upload`);
      xhr.upload.onprogress = (e) => {
        if (e.lengthComputable && onProgress) {
          onProgress(Math.round((e.loaded / e.total) * 100), e.loaded, e.total);
        }
      };
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          try {
            resolve(JSON.parse(xhr.responseText));
          } catch {
            resolve(xhr.responseText);
          }
        } else {
          reject(new Error(`${xhr.status}: ${xhr.responseText}`));
        }
      };
      xhr.onerror = () => reject(new Error("Network error during upload"));
      xhr.send(fd);
    });
  },
  process: (batchId: string) =>
    fetch(`${API_BASE}/api/process/${batchId}`, { method: "POST" }).then((r) =>
      handle<{ batch_id: string; status: string; total_files: number }>(r),
    ),
  jobStatus: (batchId: string) =>
    fetch(`${API_BASE}/api/job/${batchId}/status`).then((r) =>
      handle<{
        batch_id: string;
        status: string;
        total: number;
        processed: number;
        duplicates: number;
        failed: number;
        current_file: string;
        message: string;
      }>(r),
    ),
  downloadUrl: (params: Record<string, unknown> = {}) => {
    const format = params.format as string | undefined;
    if (format === "csv") return `${API_BASE}/api/export/csv`;
    if (format === "excel") return `${API_BASE}/api/export/excel`;
    return `${API_BASE}/api/export/download-organized`;
  },
  downloadByTypeUrl: (documentType: string) =>
    `${API_BASE}/api/export/download-by-type${qs({ document_type: documentType })}`,
  fileUrl: (id: string | number, download = false) => `${API_BASE}/api/documents/${id}/file${download ? "?download=true" : ""}`,
  deleteDocument: (id: string | number) =>
    fetch(`${API_BASE}/api/documents/${id}`, { method: "DELETE" }).then((r) => handle<unknown>(r)),
  reset: () =>
    fetch(`${API_BASE}/api/reset?confirm=true`, { method: "POST" }).then((r) => handle<unknown>(r)),
  rescan: (id?: string | number) =>
    fetch(`${API_BASE}/api/rescan${id ? `?id=${id}` : ""}`, { method: "POST" }).then((r) =>
      handle<unknown>(r),
    ),
  reclassify: (id: string | number, document_type?: string) =>
    fetch(`${API_BASE}/api/reclassify`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id, document_type }),
    }).then((r) => handle<unknown>(r)),
};
export function asArray<T>(data: { items: T[] } | T[] | undefined | null): T[] {
  if (!data) return [];
  if (Array.isArray(data)) return data;
  if ("items" in data && Array.isArray(data.items)) return data.items;
  return [];
}
