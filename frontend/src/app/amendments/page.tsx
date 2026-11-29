"use client";

import React, { useState, useEffect } from "react";
import {
  GitCompare,
  Calendar,
  AlertTriangle,
  ArrowRight,
  ShieldCheck,
  FileText,
  ExternalLink
} from "lucide-react";
import { fetchApi } from "@/lib/api";

export default function AmendmentsPage() {
  const [amendments, setAmendments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedItem, setSelectedItem] = useState<any>(null);

  useEffect(() => {
    async function loadData() {
      try {
        const res = await fetchApi<any>("/api/v1/amendments/timeline");
        setAmendments(res.amendments || []);
        if (res.amendments?.length > 0) setSelectedItem(res.amendments[0]);
      } catch (err) {
        console.error("Amendments load error:", err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  return (
    <div className="max-w-7xl mx-auto space-y-6 pb-12">
      {/* Header */}
      <div className="pb-3 border-b border-slate-800 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <GitCompare className="w-5 h-5 text-emerald-400" />
            <span>Legislative Amendment Tracker & Diff Engine</span>
            <span className="text-[10px] bg-slate-800 border border-slate-700 text-slate-300 px-2 py-0.5 rounded font-mono font-medium">
              Finance (No. 2) Act, 2024
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Visual side-by-side statutory diffs, commencement dates, and impact analysis on production calculations.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Amendments Timeline List (5 Cols) */}
        <div className="lg:col-span-5 space-y-3">
          <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
            Tracked Statutory Changes ({amendments.length})
          </div>

          <div className="space-y-2.5">
            {amendments.map((a) => (
              <div
                key={a.id}
                onClick={() => setSelectedItem(a)}
                className={`p-3.5 rounded-lg border text-xs cursor-pointer transition-colors ${
                  selectedItem?.id === a.id
                    ? "bg-slate-850 border-emerald-500/60 shadow-sm"
                    : "bg-slate-900 border-slate-800 hover:bg-slate-850/60"
                }`}
              >
                <div className="flex items-center justify-between mb-1.5">
                  <span className="font-bold text-emerald-400 font-mono">{a.section_number}</span>
                  <span className={`px-1.5 py-0.5 rounded text-[10px] font-mono font-semibold ${
                    a.impact_level === "HIGH"
                      ? "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                      : "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                  }`}>
                    {a.impact_level} IMPACT
                  </span>
                </div>
                <div className="text-[11px] font-semibold text-slate-200 mb-1">{a.amending_act}</div>
                <p className="text-[11px] text-slate-400 line-clamp-2 leading-relaxed">{a.post_amendment_summary}</p>
                <div className="flex items-center justify-between text-[10px] text-slate-500 pt-2 border-t border-slate-800/80 mt-2 font-mono">
                  <span>Effective: {a.effective_date}</span>
                  <span className="text-slate-400">{a.nature}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Side-by-Side Comparison View (7 Cols) */}
        <div className="lg:col-span-7 bg-slate-900 border border-slate-800 rounded-lg p-5">
          {selectedItem ? (
            <div className="space-y-5">
              <div className="border-b border-slate-800 pb-3">
                <div className="flex items-center space-x-2 mb-1.5 font-mono text-xs">
                  <span className="text-emerald-400 font-bold">{selectedItem.section_number}</span>
                  <span className="text-slate-500">•</span>
                  <span className="text-slate-300">{selectedItem.act_name}</span>
                </div>
                <h3 className="text-base font-bold text-white tracking-tight">{selectedItem.amending_act}</h3>
                <p className="text-xs text-slate-400 mt-1">Circular Reference: {selectedItem.circular_reference}</p>
              </div>

              {/* Side-by-Side Diff Panels */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Pre-amendment */}
                <div className="bg-slate-950/60 p-4 rounded-lg border border-slate-800 space-y-2">
                  <div className="flex items-center justify-between text-[10px] uppercase font-semibold text-rose-400 tracking-wider">
                    <span>Prior Provision</span>
                    <span className="font-mono">Legacy</span>
                  </div>
                  <p className="text-xs text-slate-300 leading-relaxed font-sans">
                    {selectedItem.pre_amendment_summary}
                  </p>
                </div>

                {/* Post-amendment */}
                <div className="bg-emerald-950/15 p-4 rounded-lg border border-emerald-800/40 space-y-2">
                  <div className="flex items-center justify-between text-[10px] uppercase font-semibold text-emerald-400 tracking-wider">
                    <span>Amended Provision</span>
                    <span className="font-mono">Current Law</span>
                  </div>
                  <p className="text-xs text-emerald-200 leading-relaxed font-sans font-medium">
                    {selectedItem.post_amendment_summary}
                  </p>
                </div>
              </div>

              {/* Operational & Computation Impact */}
              <div className="bg-slate-950/40 p-4 rounded-lg border border-slate-800 space-y-2">
                <span className="text-[10px] uppercase font-semibold text-slate-400 tracking-wider block">
                  Operational Impact on Tax Compliance & Filing
                </span>
                <p className="text-xs text-slate-200 leading-relaxed">
                  {selectedItem.operational_impact}
                </p>
              </div>

              {/* Engine Enforcement Note */}
              <div className="p-3 bg-slate-950/70 border border-slate-800 rounded flex items-center justify-between text-xs text-slate-400">
                <span className="flex items-center space-x-1.5">
                  <ShieldCheck className="w-4 h-4 text-emerald-400" />
                  <span>Enforced deterministically in TaxOS Computation Engine</span>
                </span>
                <span className="font-mono text-emerald-400">v2024.2 Verified</span>
              </div>
            </div>
          ) : (
            <div className="p-12 text-center text-slate-500 text-xs">
              Select an amendment on the left to view the side-by-side diff.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
