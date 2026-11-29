"use client";

import React, { useState, useEffect } from "react";
import {
  Receipt,
  CheckCircle2,
  AlertTriangle,
  FileQuestion,
  ShieldAlert,
  ArrowRight,
  Filter,
  RefreshCw,
  Search
} from "lucide-react";
import { formatINR } from "@/lib/formatters";
import { fetchApi } from "@/lib/api";

export default function GSTIntelligencePage() {
  const [loading, setLoading] = useState(false);
  const [reconciliation, setReconciliation] = useState<any>(null);
  const [filterStatus, setFilterStatus] = useState("ALL");
  const [searchQuery, setSearchQuery] = useState("");

  async function loadAndReconcile() {
    setLoading(true);
    try {
      // 1. Fetch sample dataset
      const sample = await fetchApi<any>("/api/v1/gst/sample-data");
      // 2. Execute deterministic reconciliation
      const res = await fetchApi<any>("/api/v1/gst/reconcile", {
        method: "POST",
        body: JSON.stringify(sample),
      });
      setReconciliation(res);
    } catch (err) {
      console.error("GST reconciliation error:", err);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAndReconcile();
  }, []);

  const filteredPairs = reconciliation?.reconciliation_pairs?.filter((pair: any) => {
    if (filterStatus !== "ALL" && pair.status !== filterStatus) return false;
    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      return (
        pair.supplier_name.toLowerCase().includes(q) ||
        pair.supplier_gstin.toLowerCase().includes(q) ||
        pair.invoice_number.toLowerCase().includes(q)
      );
    }
    return true;
  }) || [];

  return (
    <div className="max-w-7xl mx-auto space-y-6 pb-12">
      {/* Header */}
      <div className="pb-3 border-b border-slate-800 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <Receipt className="w-5 h-5 text-blue-400" />
            <span>GST Intelligence & GSTR-2B Reconciliation</span>
            <span className="text-[10px] bg-slate-800 border border-slate-700 text-slate-300 px-2 py-0.5 rounded font-mono font-medium">
              Section 16(2)(aa)
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Deterministic invoice matching between Purchase Register (Books) and GSTR-2B auto-drafted ITC.
          </p>
        </div>

        <button
          onClick={loadAndReconcile}
          disabled={loading}
          className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded text-xs font-semibold flex items-center space-x-1.5 transition-colors"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
          <span>Re-run Reconciliation</span>
        </button>
      </div>

      {/* Summary KPI Strip */}
      {reconciliation && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
            <div className="text-xs text-slate-400 font-medium mb-1">Eligible ITC Claimable</div>
            <div className="text-xl font-bold text-emerald-400 font-mono">
              {formatINR(reconciliation.eligible_itc_claimable)}
            </div>
            <p className="text-[11px] text-slate-400 mt-1">100% matched with GSTR-2B</p>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
            <div className="text-xs text-slate-400 font-medium mb-1">Blocked ITC u/s 17(5)</div>
            <div className="text-xl font-bold text-amber-400 font-mono">
              {formatINR(reconciliation.ineligible_or_blocked_itc)}
            </div>
            <p className="text-[11px] text-slate-400 mt-1">Catering / Motor Vehicle / Gifts</p>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
            <div className="text-xs text-slate-400 font-medium mb-1">Unmatched in Books (Vendor Default)</div>
            <div className="text-xl font-bold text-rose-400 font-mono">
              {reconciliation.in_books_only_count} Invoices
            </div>
            <p className="text-[11px] text-slate-400 mt-1">Missing in 2B • Hold claim</p>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
            <div className="text-xs text-slate-400 font-medium mb-1">Total Invoices Evaluated</div>
            <div className="text-xl font-bold text-white font-mono">
              {reconciliation.total_books_invoices + reconciliation.in_2b_only_count} Records
            </div>
            <p className="text-[11px] text-slate-400 mt-1">Tax Period: {reconciliation.tax_period}</p>
          </div>
        </div>
      )}

      {/* Filter & Search Bar */}
      <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-3">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="relative w-full sm:w-72">
            <Search className="w-3.5 h-3.5 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search vendor name, GSTIN, invoice..."
              className="w-full bg-slate-950 border border-slate-800 rounded pl-8 pr-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-blue-500"
            />
          </div>

          <div className="flex items-center space-x-1.5 overflow-x-auto w-full sm:w-auto text-xs">
            <span className="text-slate-400 text-[11px] mr-1 flex items-center">
              <Filter className="w-3 h-3 mr-1" /> Status:
            </span>
            {["ALL", "MATCHED_EXACT", "VALUE_MISMATCH", "IN_BOOKS_ONLY", "BLOCKED_17_5"].map((st) => (
              <button
                key={st}
                onClick={() => setFilterStatus(st)}
                className={`px-2.5 py-1 rounded text-[11px] font-medium transition-colors ${
                  filterStatus === st
                    ? "bg-blue-600 text-white"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-750"
                }`}
              >
                {st.replace(/_/g, " ")}
              </button>
            ))}
          </div>
        </div>

        {/* Invoice Discrepancy Table */}
        <div className="overflow-x-auto border border-slate-800 rounded-md">
          <table className="w-full text-xs">
            <thead>
              <tr className="bg-slate-950 text-slate-400 border-b border-slate-800 text-left text-[11px]">
                <th className="p-3 font-semibold">Vendor / GSTIN</th>
                <th className="p-3 font-semibold">Invoice No</th>
                <th className="p-3 font-semibold text-right">Books Tax</th>
                <th className="p-3 font-semibold text-right">GSTR-2B Tax</th>
                <th className="p-3 font-semibold text-right">Variance</th>
                <th className="p-3 font-semibold text-center">Match Status</th>
                <th className="p-3 font-semibold">Recommended Action & Rationale</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {filteredPairs.map((p: any, i: number) => (
                <tr key={i} className="hover:bg-slate-800/40 transition-colors">
                  <td className="p-3 font-sans">
                    <div className="font-semibold text-slate-200">{p.supplier_name}</div>
                    <div className="text-[10px] text-slate-400 font-mono">{p.supplier_gstin}</div>
                  </td>
                  <td className="p-3 text-slate-300 font-semibold">{p.invoice_number}</td>
                  <td className="p-3 text-right text-slate-300">
                    {p.books_value > 0 ? formatINR(p.books_value) : "-"}
                  </td>
                  <td className="p-3 text-right text-slate-300">
                    {p.gstr2b_value > 0 ? formatINR(p.gstr2b_value) : "-"}
                  </td>
                  <td className={`p-3 text-right font-bold ${
                    p.variance === 0 ? "text-emerald-400" : (p.variance > 0 ? "text-rose-400" : "text-amber-400")
                  }`}>
                    {formatINR(p.variance)}
                  </td>
                  <td className="p-3 text-center">
                    <span className={`inline-block px-2 py-0.5 rounded text-[10px] font-medium ${
                      p.status === "MATCHED_EXACT"
                        ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                        : p.status === "IN_BOOKS_ONLY"
                        ? "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                        : p.status === "BLOCKED_17_5"
                        ? "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                        : "bg-blue-500/10 text-blue-400 border border-blue-500/20"
                    }`}>
                      {p.status}
                    </span>
                  </td>
                  <td className="p-3 font-sans text-[11px] text-slate-300 max-w-xs">
                    <div className="font-semibold text-slate-200">{p.itc_action}</div>
                    <div className="text-[10px] text-slate-400 mt-0.5">{p.legal_rationale}</div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
