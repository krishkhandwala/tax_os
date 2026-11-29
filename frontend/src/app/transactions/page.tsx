"use client";

import React, { useState, useEffect } from "react";
import AppShell from "@/components/AppShell";
import {
  CreditCard,
  Search,
  Filter,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  ArrowUpRight,
  ArrowDownLeft,
  Tag,
  Building,
  Info,
  ChevronRight,
  ExternalLink,
  ShieldCheck
} from "lucide-react";

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [selectedTxn, setSelectedTxn] = useState<any | null>(null);

  // Live classifier inputs
  const [classifyDesc, setClassifyDesc] = useState("Payment of ₹85,000 to ABC Technologies for annual software licence");
  const [classifyAmt, setClassifyAmt] = useState("85000");
  const [classifyResult, setClassifyResult] = useState<any | null>(null);
  const [classifying, setClassifying] = useState(false);

  useEffect(() => {
    fetchTransactions();
  }, []);

  const fetchTransactions = async () => {
    try {
      setLoading(true);
      const res = await fetch("http://127.0.0.1:8000/api/v1/transactions");
      if (res.ok) {
        const data = await res.json();
        setTransactions(data);
        if (data.length > 0) setSelectedTxn(data[0]);
      }
    } catch (err) {
      console.error("Failed to load transactions", err);
    } finally {
      setLoading(false);
    }
  };

  const handleClassify = async () => {
    try {
      setClassifying(true);
      const res = await fetch("http://127.0.0.1:8000/api/v1/transactions/classify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          description: classifyDesc,
          amount: parseFloat(classifyAmt) || 0.0,
          counterparty: "ABC Technologies"
        })
      });
      if (res.ok) {
        const data = await res.json();
        setClassifyResult(data);
      }
    } catch (err) {
      console.error("Classification error", err);
    } finally {
      setClassifying(false);
    }
  };

  const filtered = transactions.filter(
    (t) =>
      t.description.toLowerCase().includes(search.toLowerCase()) ||
      t.counterparty.toLowerCase().includes(search.toLowerCase()) ||
      t.candidate_category.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Banner */}
        <div className="bg-[#1C1E5D] text-white p-6 rounded-2xl shadow-lg border border-[#2E2D8E] flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2 text-xs font-semibold text-accent uppercase tracking-wider mb-1">
              <Sparkles className="w-4 h-4" />
              <span>Transaction Intelligence & Entity Resolution Engine</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight">Financial Transactions & Tax Treatment</h1>
            <p className="text-sm text-slate-300 mt-1">
              Automated classification into PGBP expense heads, statutory TDS sections, and GST ITC eligibility.
            </p>
          </div>
          <div className="flex items-center space-x-3">
            <span className="bg-[#141544] text-xs font-mono text-emerald-400 px-3 py-1.5 rounded-xl border border-[#2E2D8E]">
              {transactions.length} Verified Records
            </span>
          </div>
        </div>

        {/* Live Classifier Sandbox */}
        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
          <div className="flex items-center space-x-2 text-primary text-xs font-bold uppercase tracking-wider mb-2">
            <CreditCard className="w-4 h-4" />
            <span>Interactive Neuro-Symbolic Tax Classifier</span>
          </div>
          <h2 className="text-lg font-bold text-slate-900">Test Live Transaction Classification</h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Input unstructured narrative from bank statements or ERP ledgers to extract structured tax provisions.
          </p>

          <div className="mt-4 grid grid-cols-1 md:grid-cols-4 gap-3">
            <div className="md:col-span-2">
              <label className="text-xs font-semibold text-slate-600 block mb-1">Transaction Description</label>
              <input
                type="text"
                value={classifyDesc}
                onChange={(e) => setClassifyDesc(e.target.value)}
                className="w-full border border-slate-300 rounded-xl px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>
            <div>
              <label className="text-xs font-semibold text-slate-600 block mb-1">Amount (₹)</label>
              <input
                type="number"
                value={classifyAmt}
                onChange={(e) => setClassifyAmt(e.target.value)}
                className="w-full border border-slate-300 rounded-xl px-3.5 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>
            <div className="flex items-end">
              <button
                onClick={handleClassify}
                disabled={classifying}
                className="w-full bg-primary hover:bg-[#252875] text-white font-semibold py-2 px-4 rounded-xl text-sm transition shadow flex items-center justify-center space-x-2"
              >
                <Sparkles className={`w-4 h-4 ${classifying ? "animate-spin" : ""}`} />
                <span>{classifying ? "Classifying..." : "Analyze Tax Law"}</span>
              </button>
            </div>
          </div>

          {classifyResult && (
            <div className="mt-4 p-4 rounded-xl border border-primary/20 bg-primary/5 grid grid-cols-1 md:grid-cols-4 gap-4 text-xs">
              <div>
                <span className="text-slate-500 font-medium block">Candidate Category</span>
                <span className="font-bold text-slate-900 text-sm mt-0.5 block">{classifyResult.candidate_category}</span>
                <span className="text-[10px] text-emerald-600 font-bold">{(classifyResult.confidence * 100).toFixed(0)}% Confidence</span>
              </div>
              <div>
                <span className="text-slate-500 font-medium block">Statutory Section</span>
                <span className="font-mono text-primary font-bold text-xs mt-0.5 block">{classifyResult.applicable_section}</span>
              </div>
              <div>
                <span className="text-slate-500 font-medium block">TDS Applicability</span>
                <span className="font-bold text-slate-900 text-xs mt-0.5 block">
                  {classifyResult.tds_deduction_required ? `TDS @ ${classifyResult.tds_rate}%` : "No TDS Required"}
                </span>
                <span className="text-[10px] text-slate-500">Threshold: ₹{classifyResult.tds_threshold.toLocaleString("en-IN")}</span>
              </div>
              <div>
                <span className="text-slate-500 font-medium block">GST ITC Status</span>
                <span className="font-bold text-emerald-700 text-xs mt-0.5 block">{classifyResult.itc_eligibility}</span>
              </div>
            </div>
          )}
        </div>

        {/* Transactions Table & Details Pane */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
            <div className="p-4 border-b border-slate-100 flex items-center justify-between">
              <div className="relative flex-1 max-w-sm">
                <Search className="w-4 h-4 absolute left-3 top-2.5 text-slate-400" />
                <input
                  type="text"
                  placeholder="Search counterparty or section..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="w-full pl-9 pr-3 py-1.5 border border-slate-200 rounded-lg text-xs focus:outline-none focus:ring-1 focus:ring-primary"
                />
              </div>
              <span className="text-xs text-slate-500 font-medium">{filtered.length} Transactions</span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-semibold uppercase">
                  <tr>
                    <th className="px-4 py-3">Txn Date / ID</th>
                    <th className="px-4 py-3">Counterparty</th>
                    <th className="px-4 py-3">Category</th>
                    <th className="px-4 py-3 text-right">Amount (₹)</th>
                    <th className="px-4 py-3 text-center">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {filtered.map((t) => (
                    <tr
                      key={t.id}
                      onClick={() => setSelectedTxn(t)}
                      className={`hover:bg-slate-50 cursor-pointer transition ${
                        selectedTxn?.id === t.id ? "bg-primary/5 font-semibold" : ""
                      }`}
                    >
                      <td className="px-4 py-3">
                        <div className="font-medium text-slate-900">{t.date}</div>
                        <div className="font-mono text-[10px] text-slate-400">{t.id}</div>
                      </td>
                      <td className="px-4 py-3">
                        <div className="font-bold text-slate-900">{t.counterparty}</div>
                        <div className="text-[10px] text-slate-500 truncate max-w-[180px]">{t.description}</div>
                      </td>
                      <td className="px-4 py-3">
                        <span className="bg-slate-100 text-slate-700 px-2 py-0.5 rounded text-[10px] font-mono font-medium">
                          {t.candidate_category}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-right font-mono font-bold text-slate-900">
                        ₹{t.amount.toLocaleString("en-IN")}
                      </td>
                      <td className="px-4 py-3 text-center">
                        {t.requires_review ? (
                          <span className="bg-amber-100 text-amber-800 text-[10px] px-2 py-0.5 rounded font-bold">
                            Review
                          </span>
                        ) : (
                          <span className="bg-emerald-100 text-emerald-800 text-[10px] px-2 py-0.5 rounded font-bold">
                            Verified
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Right Audit Evidence Drawer */}
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 space-y-4">
            {selectedTxn ? (
              <>
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <span className="text-xs font-mono font-bold text-primary">{selectedTxn.id}</span>
                  <span className="text-[10px] bg-slate-100 px-2 py-0.5 rounded text-slate-600 font-mono">
                    {selectedTxn.transaction_type}
                  </span>
                </div>

                <div>
                  <h3 className="text-base font-bold text-slate-900">{selectedTxn.counterparty}</h3>
                  <p className="text-xs text-slate-500 mt-1">{selectedTxn.description}</p>
                </div>

                <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-200 space-y-2 text-xs">
                  <div className="flex justify-between">
                    <span className="text-slate-500">Gross Amount:</span>
                    <span className="font-mono font-bold text-slate-900">₹{selectedTxn.amount.toLocaleString("en-IN")}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500">Invoice Number:</span>
                    <span className="font-mono text-slate-700">{selectedTxn.invoice_number || "N/A"}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500">GSTIN:</span>
                    <span className="font-mono text-slate-700">{selectedTxn.counterparty_gstin || "Unregistered"}</span>
                  </div>
                </div>

                <div className="space-y-2">
                  <span className="text-xs font-bold text-slate-800 uppercase tracking-wider block">Statutory Treatment</span>
                  <div className="p-3 bg-primary/5 rounded-xl border border-primary/20 text-xs">
                    <div className="font-mono font-bold text-primary">{selectedTxn.applicable_section}</div>
                    <div className="text-[11px] text-slate-600 mt-1">
                      TDS Applicable: {selectedTxn.tds_rate_applicable ? `${selectedTxn.tds_rate_applicable}%` : "Nil"} • ITC Status:{" "}
                      {selectedTxn.itc_eligible ? "Eligible" : "Blocked u/s 17(5)"}
                    </div>
                  </div>
                </div>

                <div className="pt-2">
                  <button className="w-full bg-[#1C1E5D] hover:bg-[#252875] text-white py-2 px-3 rounded-xl text-xs font-semibold transition flex items-center justify-center space-x-2">
                    <ShieldCheck className="w-4 h-4 text-accent" />
                    <span>Confirm Statutory Audit Classification</span>
                  </button>
                </div>
              </>
            ) : (
              <div className="text-center py-12 text-slate-400 text-xs">Select a transaction to inspect evidence</div>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
