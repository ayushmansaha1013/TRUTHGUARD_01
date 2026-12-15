"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

interface KeyStatus {
  encryption_enabled: boolean;
  algorithm: string;
  active_kek_version: number;
  total_wrapped_deks: number;
  storage_backend: string;
}

interface RotateResult {
  previous_kek_version: number;
  new_kek_version: number;
  rewrapped_deks: number;
  new_kek_b64: string;
}

export default function KeyManagementPage() {
  const [status, setStatus] = useState<KeyStatus | null>(null);
  const [rotating, setRotating] = useState(false);
  const [result, setResult] = useState<RotateResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadStatus = () => {
    api
      .get<KeyStatus>("/keys/status")
      .then((res) => setStatus(res.data))
      .catch((err) => setError(err?.response?.data?.detail || "Admin or Manager role required."));
  };

  useEffect(() => {
    loadStatus();
  }, []);

  const handleRotate = async () => {
    setRotating(true);
    setError(null);
    try {
      const res = await api.post<RotateResult>("/keys/rotate", {});
      setResult(res.data);
      loadStatus();
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      setError(detail || "Key rotation failed (Admin role required).");
    } finally {
      setRotating(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Encryption Key Management</h1>
        <p className="text-sm text-slate-400">
          Milestone 2 — Envelope KEK status, wrapped DEK inventory, and zero-reencryption key rotation.
        </p>
      </div>

      {error && (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200">
          {error}
        </div>
      )}

      {status && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-400">Algorithm</p>
            <p className="text-sm font-semibold text-white mt-1">{status.algorithm}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-400">Active KEK Version</p>
            <p className="text-2xl font-bold text-cyan-400 mt-1">v{status.active_kek_version}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-400">Wrapped File DEKs</p>
            <p className="text-2xl font-bold text-white mt-1">{status.total_wrapped_deks}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-400">Storage Backend</p>
            <p className="text-2xl font-bold text-emerald-400 mt-1 uppercase">{status.storage_backend}</p>
          </div>
        </div>
      )}

      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 space-y-4">
        <h2 className="text-lg font-semibold text-white">Master KEK Rotation</h2>
        <p className="text-sm text-slate-400">
          Rotating the Master Key Encryption Key (KEK) re-wraps every 32-byte File DEK in the database
          without re-encrypting stored file blobs.
        </p>
        <button
          onClick={handleRotate}
          disabled={rotating}
          className="rounded-lg bg-cyan-500 hover:bg-cyan-400 disabled:opacity-50 text-slate-950 font-semibold px-4 py-2 text-sm transition"
        >
          {rotating ? "Rotating KEK..." : "Rotate Master KEK Now"}
        </button>

        {result && (
          <div className="rounded-lg border border-emerald-500/40 bg-emerald-500/10 p-4 text-xs text-emerald-200 space-y-1">
            <p className="font-semibold">
              KEK rotated: v{result.previous_kek_version} → v{result.new_kek_version} ({result.rewrapped_deks} DEKs re-wrapped)
            </p>
            <p className="break-all font-mono text-emerald-300">
              New MASTER_KEK_B64: {result.new_kek_b64}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
