import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Slider } from "@/components/ui/slider";
import { Switch } from "@/components/ui/switch";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { toast } from "sonner";
import { API_BASE } from "@/lib/api";

export const Route = createFileRoute("/settings")({
  head: () => ({ meta: [{ title: "Settings — Smart Document Organizer" }] }),
  component: SettingsPage,
});

interface Settings {
  apiUrl: string;
  confidenceThreshold: number;
  ocrThreshold: number;
  maxUploadMb: number;
  darkMode: boolean;
  language: string;
}

const DEFAULTS: Settings = {
  apiUrl: API_BASE,
  confidenceThreshold: 70,
  ocrThreshold: 60,
  maxUploadMb: 500,
  darkMode: false,
  language: "en",
};

function SettingsPage() {
  const [s, setS] = useState<Settings>(DEFAULTS);

  useEffect(() => {
    const raw = localStorage.getItem("smart-doc-settings");
    if (raw) {
      try {
        setS({ ...DEFAULTS, ...JSON.parse(raw) });
      } catch {
        /* ignore */
      }
    }
    setS((cur) => ({
      ...cur,
      darkMode: document.documentElement.classList.contains("dark"),
    }));
  }, []);

  const save = () => {
    localStorage.setItem("smart-doc-settings", JSON.stringify(s));
    document.documentElement.classList.toggle("dark", s.darkMode);
    localStorage.setItem("theme", s.darkMode ? "dark" : "light");
    toast.success("Settings saved");
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Settings</h1>
        <p className="text-sm text-muted-foreground">
          Configure thresholds, theme, and backend URL.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>API</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label>Backend URL</Label>
            <Input
              value={s.apiUrl}
              onChange={(e) => setS({ ...s, apiUrl: e.target.value })}
              placeholder="http://localhost:8000"
            />
            <p className="text-xs text-muted-foreground">
              Set the <code>VITE_API_URL</code> env var to make this persistent across reloads.
            </p>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Pipeline Thresholds</CardTitle>
        </CardHeader>
        <CardContent className="space-y-6">
          <div>
            <div className="mb-2 flex justify-between">
              <Label>Classification confidence threshold</Label>
              <span className="text-sm font-medium">{s.confidenceThreshold}%</span>
            </div>
            <Slider
              value={[s.confidenceThreshold]}
              max={100}
              step={1}
              onValueChange={(v) => setS({ ...s, confidenceThreshold: v[0] })}
            />
          </div>
          <div>
            <div className="mb-2 flex justify-between">
              <Label>OCR confidence threshold</Label>
              <span className="text-sm font-medium">{s.ocrThreshold}%</span>
            </div>
            <Slider
              value={[s.ocrThreshold]}
              max={100}
              step={1}
              onValueChange={(v) => setS({ ...s, ocrThreshold: v[0] })}
            />
          </div>
          <div className="space-y-2">
            <Label>Maximum upload size (MB)</Label>
            <Input
              type="number"
              value={s.maxUploadMb}
              onChange={(e) => setS({ ...s, maxUploadMb: Number(e.target.value) })}
            />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Appearance & Locale</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <Label>Dark mode</Label>
              <p className="text-xs text-muted-foreground">Switch the entire UI to dark theme.</p>
            </div>
            <Switch
              checked={s.darkMode}
              onCheckedChange={(v) => setS({ ...s, darkMode: v })}
            />
          </div>
          <div className="space-y-2">
            <Label>Language</Label>
            <Select value={s.language} onValueChange={(v) => setS({ ...s, language: v })}>
              <SelectTrigger className="md:w-72">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="en">English</SelectItem>
                <SelectItem value="hi">हिन्दी</SelectItem>
                <SelectItem value="es">Español</SelectItem>
                <SelectItem value="fr">Français</SelectItem>
                <SelectItem value="de">Deutsch</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      <div className="flex justify-end">
        <Button onClick={save}>Save changes</Button>
      </div>
    </div>
  );
}
