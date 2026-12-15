"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { api } from "@/lib/api";

interface PublicShareMeta {
  file_name: string;
  mime_type: string;
  size_bytes: number;
  permission: string;
  has_password: boolean;
  max_downloads: number | null;
  download_count: number;
  expires_at: string | null;
  is_expired: boolean;
}

export default function PublicSharePage() {
  const params = useParams<{ token: string }>();
  const token = params?.token;
  const [meta, setMeta] = useState<PublicShareMeta | null>(null);
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    if (!token) return;
    api
      .get<PublicShareMeta>(`/shares/public/${token}`)
      .then((res) => setMeta(res.data))
      .catch((err) => {
        setError(err?.response?.data?.detail || "Share link is invalid, revoked, or expired.");
      });
  }, [token]);

  const handleDownload = async () => {
    if (!token || !meta) return;
    setDownloading(true);
    setError(null);
    try {
      const res = await api.get(`/shares/public/${token}/download`, {
        params: meta.has_password ? { password } : undefined,
        responseType: "blob",
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement("a");
      a.href = url;
      a.download = meta.file_name;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      setMeta({ ...meta, download_count: meta.download_count + 1 });
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      setError(detail || "Download failed. Check the password or link status.");
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-6">
      <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900/80 p-8 shadow-2xl">
        <div className="mb-6 flex items-center gap-3">
          <div className="h-10 w-10 rounded-xl bg-cyan-500/20 border border-cyan-400/40 flex items-center justify-center text-cyan-300 font-bold">
            TS
          </div>
          <div>
            <h1 className="text-lg font-semibold">TrustShare Encrypted Share</h1>
            <p className="text-xs text-slate-400">AES-256-GCM • Temporary Access Gate</p>
          </div>
        </div>

        {error && (
          <div className="mb-4 rounded-lg border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
            {error}
          </div>
        )}

        {!meta && !error && <p className="text-sm text-slate-400">Verifying share link...</p>}

        {meta && (
          <div className="space-y-4">
            <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-4 space-y-1">
              <p className="font-medium text-white break-all">{meta.file_name}</p>
              <p className="text-xs text-slate-400">
                {(meta.size_bytes / 1024).toFixed(1)} KB • {meta.mime_type}
              </p>
              <p className="text-xs text-cyan-300 pt-1">
                Downloads: {meta.download_count}
                {meta.max_downloads ? ` / ${meta.max_downloads}` : " (unlimited)"}
                {meta.expires_at ? ` • Expires ${new Date(meta.expires_at).toLocaleString()}` : ""}
              </p>
            </div>

            {meta.has_password && (
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1">
                  Share Password Required
                </label>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter share password"
                  className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-cyan-400 focus:outline-none"
                />
              </div>
            )}

            <button
              onClick={handleDownload}
              disabled={downloading || meta.is_expired}
              className="w-full rounded-lg bg-cyan-500 hover:bg-cyan-400 disabled:opacity-50 text-slate-950 font-semibold py-2.5 text-sm transition"
            >
              {downloading ? "Decrypting & Downloading..." : "Decrypt & Download File"}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
