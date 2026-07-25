import { createFileRoute, Link } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Search as SearchIcon, Eye } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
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
import { api, asArray, type DocumentRecord } from "@/lib/api";
import { ConfidenceBadge } from "@/components/ConfidenceBadge";

export const Route = createFileRoute("/search")({
  head: () => ({
    meta: [
      { title: "Search — Smart Document Organizer" },
      { name: "description", content: "Search by person, IDs, OCR text and more." },
    ],
  }),
  component: SearchPage,
});

function SearchPage() {
  const [form, setForm] = useState({
    person_name: "",
    aadhaar: "",
    pan: "",
    account_number: "",
    bill_number: "",
    mobile: "",
    ocr_text: "",
    document_type: "",
    date_from: "",
    date_to: "",
    min_confidence: "",
    duplicate: "all",
  });
  const [query, setQuery] = useState<Record<string, unknown> | null>(null);

  const { data, isFetching } = useQuery({
    queryKey: ["search", query],
    queryFn: () => api.search(query!),
    enabled: !!query,
  });

  const items = asArray<DocumentRecord>(data as never);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const params: Record<string, unknown> = {};
    Object.entries(form).forEach(([k, v]) => {
      if (v && v !== "all") params[k] = v;
    });
    setQuery(params);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Search</h1>
        <p className="text-sm text-muted-foreground">
          Search across OCR text, names, and extracted IDs.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Filters</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={submit} className="grid gap-4 md:grid-cols-3">
            <Field label="Person Name" v={form.person_name} on={(v) => setForm({ ...form, person_name: v })} />
            <Field label="Aadhaar Number" v={form.aadhaar} on={(v) => setForm({ ...form, aadhaar: v })} />
            <Field label="PAN Number" v={form.pan} on={(v) => setForm({ ...form, pan: v })} />
            <Field label="Account Number" v={form.account_number} on={(v) => setForm({ ...form, account_number: v })} />
            <Field label="Bill Number" v={form.bill_number} on={(v) => setForm({ ...form, bill_number: v })} />
            <Field label="Mobile Number" v={form.mobile} on={(v) => setForm({ ...form, mobile: v })} />
            <Field label="OCR Text" v={form.ocr_text} on={(v) => setForm({ ...form, ocr_text: v })} />
            <Field label="Document Type" v={form.document_type} on={(v) => setForm({ ...form, document_type: v })} />
            <Field label="Min Confidence (0-100)" v={form.min_confidence} on={(v) => setForm({ ...form, min_confidence: v })} />
            <Field label="Date From" type="date" v={form.date_from} on={(v) => setForm({ ...form, date_from: v })} />
            <Field label="Date To" type="date" v={form.date_to} on={(v) => setForm({ ...form, date_to: v })} />
            <div className="flex flex-col gap-2">
              <Label>Duplicate Status</Label>
              <Select value={form.duplicate} onValueChange={(v) => setForm({ ...form, duplicate: v })}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All</SelectItem>
                  <SelectItem value="yes">Duplicates only</SelectItem>
                  <SelectItem value="no">Originals only</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="md:col-span-3">
              <Button type="submit">
                <SearchIcon className="h-4 w-4" /> Search
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      {query && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">
              {isFetching ? "Searching…" : `${items.length} results`}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>File</TableHead>
                    <TableHead>Type</TableHead>
                    <TableHead>Person</TableHead>
                    <TableHead>ID</TableHead>
                    <TableHead>Confidence</TableHead>
                    <TableHead></TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {items.map((d) => (
                    <TableRow key={d.id}>
                      <TableCell className="max-w-[280px] truncate font-medium">
                        {d.organized_filename || d.new_filename || d.file_name || d.original_filename}
                      </TableCell>
                      <TableCell>{d.document_type ?? "—"}</TableCell>
                      <TableCell>{d.person_name || d.organization || d.bank_name || "—"}</TableCell>
                      <TableCell className="font-mono text-xs">{d.id_number || d.aadhaar_number || d.pan_number || d.passport_number || d.account_number || d.bill_number || "—"}</TableCell>
                      <TableCell>
                        <ConfidenceBadge value={d.confidence ?? d.confidence_score ?? 0} />
                      </TableCell>
                      <TableCell className="text-right">
                        <Button asChild variant="ghost" size="icon">
                          <Link to="/documents/$id" params={{ id: String(d.id) }}>
                            <Eye className="h-4 w-4" />
                          </Link>
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                  {items.length === 0 && !isFetching && (
                    <TableRow>
                      <TableCell colSpan={6} className="text-center text-muted-foreground">
                        No matches.
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

function Field({
  label,
  v,
  on,
  type = "text",
}: {
  label: string;
  v: string;
  on: (v: string) => void;
  type?: string;
}) {
  return (
    <div className="flex flex-col gap-2">
      <Label>{label}</Label>
      <Input type={type} value={v} onChange={(e) => on(e.target.value)} />
    </div>
  );
}
