"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

interface AnalyticsData {
  total_files: number;
  total_bytes: number;
  total_versions: number;
  active_share_links: number;
  by_category: Record<string, number>;
  users: Array<{
    email: string;
    role: string;
    used_bytes: number;
    quota_bytes: number;
    usage_pct: number;
  }>;
}

interface NotificationItem {
  id: string;
  event_type: string;
  severity: string;
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
}

export default function AnalyticsAndAlertsPage() {
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [unread, setUnread] = useState(0);
  const [scanning, setScanning] = useState(false);

  const loadAll = () => {
    api.get<AnalyticsData>("/monitoring/analytics").then((r) => setAnalytics(r.data)).catch(() => {});
    api
      .get<{ unread_count: number; items: NotificationItem[] }>("/monitoring/notifications")
      .then((r) => {
        setNotifications(r.data.items);
        setUnread(r.data.unread_count);
      })
      .catch(() => {});
  };

  useEffect(() => {
    loadAll();
  }, []);

  const runScan = async () => {
    setScanning(true);
    try {
      await api.post("/monitoring/scan");
      loadAll();
    } finally {
      setScanning(false);
    }
  };

  const downloadCsvReport = async () => {
    const res = await api.get("/monitoring/report?format=csv", { responseType: "blob" });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const a = document.createElement("a");
    a.href = url;
    a.download = "trustshare-security-report.csv";
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  };

  const markRead = async (id: string) => {
    await api.post(`/monitoring/notifications/${id}/read`);
    loadAll();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Monitoring, Alerts & Analytics</h1>
          <p className="text-sm text-slate-400">
            Milestone 3 — Storage usage, suspicious activity detection, security alerts, and CSV reports.
          </p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={runScan}
            disabled={scanning}
            className="rounded-lg bg-cyan-500 hover:bg-cyan-400 disabled:opacity-50 text-slate-950 font-semibold px-4 py-2 text-sm transition"
          >
            {scanning ? "Scanning..." : "Run Security Scan"}
          </button>
          <button
            onClick={downloadCsvReport}
            className="rounded-lg border border-slate-700 hover:border-cyan-400 text-slate-200 px-4 py-2 text-sm transition"
          >
            Export CSV Report
          </button>
        </div>
      </div>

      {analytics && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-400">Total Encrypted Files</p>
            <p className="text-2xl font-bold text-white mt-1">{analytics.total_files}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-400">Total Storage Used</p>
            <p className="text-2xl font-bold text-cyan-400 mt-1">
              {(analytics.total_bytes / 1024).toFixed(1)} KB
            </p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-400">File Versions</p>
            <p className="text-2xl font-bold text-white mt-1">{analytics.total_versions}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-400">Active Share Links</p>
            <p className="text-2xl font-bold text-emerald-400 mt-1">{analytics.active_share_links}</p>
          </div>
        </div>
      )}

      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-white">
            Security Alerts & Notifications ({unread} unread)
          </h2>
        </div>
        {notifications.length === 0 ? (
          <p className="text-sm text-slate-400">
            No alerts yet. Click &ldquo;Run Security Scan&rdquo; to analyze recent audit events.
          </p>
        ) : (
          <div className="space-y-2">
            {notifications.map((n) => (
              <div
                key={n.id}
                className={`rounded-lg border p-3 flex items-start justify-between gap-4 ${
                  n.is_read
                    ? "border-slate-800 bg-slate-950/40"
                    : "border-cyan-500/40 bg-cyan-500/5"
                }`}
              >
                <div>
                  <p className="text-sm font-semibold text-white">
                    [{n.severity.toUpperCase()}] {n.title}
                  </p>
                  <p className="text-xs text-slate-400 mt-0.5">{n.message}</p>
                </div>
                {!n.is_read && (
                  <button
                    onClick={() => markRead(n.id)}
                    className="text-xs text-cyan-400 hover:underline shrink-0"
                  >
                    Mark read
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
