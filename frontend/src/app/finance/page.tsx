"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  Receipt,
  FileCheck2,
  AlertTriangle,
  CheckCircle2,
  Clock,
  ArrowRight,
  TrendingDown,
  TrendingUp,
  Download,
  Upload,
  RefreshCw,
  Sparkles,
  Bot,
  ShieldAlert,
  CreditCard,
  Briefcase,
  FileSpreadsheet,
  Cpu
} from "lucide-react";
import { formatINR } from "@/lib/formatters";

export default function FinanceCommandPage() {
  const [activeTab, setActiveTab] = useState<"gstr2b" | "tds26as" | "msme" | "ai_model">("gstr2b");
  const [gstr2bData, setGstr2bData] = useState<any | null>(null);
  const [tdsData, setTdsData] = useState<any | null>(null);
  const [msmeData, setMsmeData] = useState<any | null>(null);
  const [loading, setLoading] = useState(false);

  // AI Advisor State
  const [aiQuery, setAiQuery] = useState("Can we claim ITC if supplier has not uploaded invoice in GSTR-1 and invoice is not in GSTR-2B?");
  const [aiResult, setAiResult] = useState<any | null>(null);
  const [aiLoading, setAiLoading] = useState(false);

  // Training state
  const [training, setTraining] = useState(false);
  const [trainingResult, setTrainingResult] = useState<any | null>(null);

  useEffect(() => {
    loadAllReconciliations();
  }, []);

  const loadAllReconciliations = async () => {
    try {
      setLoading(true);
      const [res2b, resTds, resMsme] = await Promise.all([
        fetch("http://127.0.0.1:8000/api/v1/finance/reconcile-gstr2b").then((r) => r.json()),
        fetch("http://127.0.0.1:8000/api/v1/finance/reconcile-26as").then((r) => r.json()),
        fetch("http://127.0.0.1:8000/api/v1/finance/audit-msme-43bh").then((r) => r.json())
      ]);
      setGstr2bData(res2b);
      setTdsData(resTds);
      setMsmeData(resMsme);
    } catch (err) {
      console.error("Failed to load finance reconciliations", err);
    } finally {
      setLoading(false);
    }
  };

  const handleConsultAI = async () => {
    try {
      setAiLoading(true);
      const res = await fetch("http://127.0.0.1:8000/api/v1/finance/ai-advisor", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: aiQuery })
      });
      if (res.ok) {
        const data = await res.json();
        setAiResult(data);
      }
    } catch (err) {
      console.error("AI consult error", err);
    } finally {
      setAiLoading(false);
    }
  };

  const handleTrainModel = async () => {
    try {
      setTraining(true);
      const res = await fetch("http://127.0.0.1:8000/api/v1/finance/train-model", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ epochs: 15, learning_rate: 0.01 })
      });
      if (res.ok) {
        const data = await res.json();
        setTrainingResult(data);
      }
    } catch (err) {
      console.error("Training error", err);
    } finally {
      setTraining(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-[#1C1E5D] text-white p-6 rounded-2xl shadow-lg border border-[#2E2D8E] flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-semibold text-accent uppercase tracking-wider mb-1">
            <Briefcase className="w-4 h-4" />
            <span>Finance Command Center • Processing & Reconciliation Engine</span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight">Financial Reconciliations & Audit Suite</h1>
          <p className="text-xs text-slate-300 mt-1 max-w-2xl">
            Match Books vs GSTR-2B under Section 16(2)(aa), reconcile Form 26AS TDS credits, and audit Section 43B(h) MSME 45-day payment disallowances.
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <button
            onClick={loadAllReconciliations}
            disabled={loading}
            className="px-4 py-2 bg-accent hover:bg-accent-hover text-white rounded-xl text-xs font-semibold transition shadow flex items-center space-x-2"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
            <span>Re-Run All Reconciliations</span>
          </button>
        </div>
      </div>

      {/* Top 3 High-Impact KPI Badges */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500 uppercase">
            <span>Eligible ITC (GSTR-3B)</span>
            <span className="text-emerald-600 font-bold">S.16(2)(aa) OK</span>
          </div>
          <div className="text-2xl font-bold text-emerald-600 mt-2 font-mono">
            ₹{gstr2bData ? gstr2bData.summary.eligible_itc_claimable.toLocaleString("en-IN") : "0"}
          </div>
          <span className="text-xs text-slate-500 mt-1 block">
            {gstr2bData ? gstr2bData.summary.matched_count : 0} of {gstr2bData ? gstr2bData.summary.total_books_invoices : 0} Invoices Fully Matched
          </span>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500 uppercase">
            <span>Blocked / Missing ITC Risk</span>
            <span className="text-amber-600 font-bold">Variance</span>
          </div>
          <div className="text-2xl font-bold text-amber-600 mt-2 font-mono">
            ₹{gstr2bData ? gstr2bData.summary.blocked_or_delayed_itc.toLocaleString("en-IN") : "0"}
          </div>
          <span className="text-xs text-slate-500 mt-1 block">
            Supplier omitted in GSTR-1 or filed lower value
          </span>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500 uppercase">
            <span>MSME 43B(h) Disallowance</span>
            <span className="text-rose-600 font-bold">&gt; 45 Days Overdue</span>
          </div>
          <div className="text-2xl font-bold text-rose-600 mt-2 font-mono">
            ₹{msmeData ? msmeData.total_disallowed_amount.toLocaleString("en-IN") : "0"}
          </div>
          <span className="text-xs text-slate-500 mt-1 block">
            Estimated Tax Add-back Impact: ₹{msmeData ? msmeData.estimated_tax_penalty.toLocaleString("en-IN") : "0"}
          </span>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="border-b border-slate-200 flex space-x-6 text-xs font-bold uppercase tracking-wider">
        <button
          onClick={() => setActiveTab("gstr2b")}
          className={`pb-3 flex items-center space-x-2 border-b-2 transition ${
            activeTab === "gstr2b" ? "border-primary text-primary" : "border-transparent text-slate-500 hover:text-slate-900"
          }`}
        >
          <Receipt className="w-4 h-4" />
          <span>1. GSTR-2B vs Purchase Register</span>
        </button>

        <button
          onClick={() => setActiveTab("tds26as")}
          className={`pb-3 flex items-center space-x-2 border-b-2 transition ${
            activeTab === "tds26as" ? "border-primary text-primary" : "border-transparent text-slate-500 hover:text-slate-900"
          }`}
        >
          <CreditCard className="w-4 h-4" />
          <span>2. Form 26AS TDS Matcher</span>
        </button>

        <button
          onClick={() => setActiveTab("msme")}
          className={`pb-3 flex items-center space-x-2 border-b-2 transition ${
            activeTab === "msme" ? "border-primary text-primary" : "border-transparent text-slate-500 hover:text-slate-900"
          }`}
        >
          <Clock className="w-4 h-4" />
          <span>3. MSME S.43B(h) 45-Day Audit</span>
        </button>

        <button
          onClick={() => setActiveTab("ai_model")}
          className={`pb-3 flex items-center space-x-2 border-b-2 transition ${
            activeTab === "ai_model" ? "border-primary text-primary" : "border-transparent text-slate-500 hover:text-slate-900"
          }`}
        >
          <Cpu className="w-4 h-4" />
          <span>4. Domain AI Model (Vast Corpus)</span>
        </button>
      </div>

      {/* Tab 1: GSTR-2B vs Purchase Register */}
      {activeTab === "gstr2b" && gstr2bData && (
        <div className="space-y-4">
          <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-slate-900">Section 16(2)(aa) Invoice Reconciliation Matrix</h2>
              <p className="text-xs text-slate-500">
                Audited matching against supplier GSTR-1 filings to ensure full credit safety before filing GSTR-3B.
              </p>
            </div>
            <div className="flex items-center space-x-2">
              <span className="text-xs font-mono bg-emerald-50 text-emerald-700 px-3 py-1 rounded-lg border border-emerald-200 font-bold">
                Health: {gstr2bData.summary.reconciliation_health_score}% Safe
              </span>
            </div>
          </div>

          {/* Missing in GSTR-2B Alert Card */}
          {gstr2bData.missing_in_2b_invoices.length > 0 && (
            <div className="bg-rose-50 border border-rose-200 rounded-2xl p-5 space-y-3">
              <div className="flex items-center space-x-2 text-rose-800 text-xs font-bold uppercase">
                <AlertTriangle className="w-4 h-4" />
                <span>Action Required: Invoices Missing in GSTR-2B (Supplier Did Not File GSTR-1)</span>
              </div>
              <p className="text-xs text-rose-700">
                Under Section 16(2)(aa), taking ITC on these invoices triggers automatic demand notices under Section 73 with 18% penal interest.
              </p>
              <div className="divide-y divide-rose-200/60 bg-white rounded-xl border border-rose-200 p-3 text-xs">
                {gstr2bData.missing_in_2b_invoices.map((inv: any, idx: number) => (
                  <div key={idx} className="py-2.5 flex items-center justify-between">
                    <div>
                      <span className="font-bold text-slate-900">{inv.supplier_name}</span>
                      <span className="text-slate-400 mx-2">•</span>
                      <span className="font-mono text-slate-600">Inv: {inv.invoice_number}</span>
                      <span className="text-slate-400 mx-2">•</span>
                      <span className="font-mono text-slate-600">GSTIN: {inv.supplier_gstin}</span>
                    </div>
                    <div className="flex items-center space-x-4">
                      <span className="font-mono font-bold text-rose-600">Blocked ITC: ₹{inv.books_tax.toLocaleString("en-IN")}</span>
                      <button className="px-3 py-1 bg-rose-600 hover:bg-rose-700 text-white rounded-lg text-[11px] font-semibold transition">
                        Generate Vendor Notice
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Tax Discrepancy Card */}
          {gstr2bData.mismatched_invoices.length > 0 && (
            <div className="bg-amber-50 border border-amber-200 rounded-2xl p-5 space-y-3">
              <div className="flex items-center space-x-2 text-amber-800 text-xs font-bold uppercase">
                <AlertTriangle className="w-4 h-4" />
                <span>Tax Amount Discrepancy Detected (Supplier Filed Lower Value in GSTR-1)</span>
              </div>
              <div className="bg-white rounded-xl border border-amber-200 p-3 text-xs divide-y divide-amber-100">
                {gstr2bData.mismatched_invoices.map((inv: any, idx: number) => (
                  <div key={idx} className="py-2.5 flex items-center justify-between">
                    <div>
                      <span className="font-bold text-slate-900">{inv.supplier_name}</span>
                      <span className="font-mono text-slate-500 ml-2">({inv.invoice_number})</span>
                      <div className="text-[11px] text-amber-700 mt-0.5">{inv.statutory_note}</div>
                    </div>
                    <div className="text-right">
                      <div className="font-mono text-xs text-slate-500">Books: ₹{inv.books_tax.toLocaleString("en-IN")} vs 2B: ₹{inv.twob_tax.toLocaleString("en-IN")}</div>
                      <span className="text-[11px] font-bold text-amber-700">Variance: ₹{inv.variance.toLocaleString("en-IN")}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Fully Matched Invoices Table */}
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
            <div className="p-4 border-b border-slate-100 flex items-center justify-between">
              <span className="text-xs font-bold text-slate-900 uppercase">Fully Matched & Claimable in GSTR-3B</span>
              <span className="text-xs font-mono text-emerald-600 font-bold">{gstr2bData.matched_invoices.length} Verified Invoices</span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase font-semibold">
                  <tr>
                    <th className="px-4 py-3">Supplier Name / GSTIN</th>
                    <th className="px-4 py-3">Invoice Number</th>
                    <th className="px-4 py-3 text-right">Eligible ITC (₹)</th>
                    <th className="px-4 py-3 text-center">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {gstr2bData.matched_invoices.map((inv: any, idx: number) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="px-4 py-3">
                        <div className="font-bold text-slate-900">{inv.supplier_name}</div>
                        <div className="font-mono text-[10px] text-slate-400">{inv.supplier_gstin}</div>
                      </td>
                      <td className="px-4 py-3 font-mono text-slate-700">{inv.invoice_number}</td>
                      <td className="px-4 py-3 text-right font-mono font-bold text-emerald-600">
                        ₹{inv.books_tax.toLocaleString("en-IN")}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span className="bg-emerald-100 text-emerald-800 text-[10px] font-bold px-2 py-0.5 rounded">
                          100% MATCHED
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: TDS vs Form 26AS */}
      {activeTab === "tds26as" && tdsData && (
        <div className="space-y-4">
          <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-slate-900">Form 26AS TDS Credit Reconciliation</h2>
              <p className="text-xs text-slate-500">
                Matches TDS deducted by clients against Form 26AS Part A credits to claim tax credit under Section 199.
              </p>
            </div>
            <div className="text-right">
              <span className="text-xs text-slate-400 block">Unmatched Shortfall</span>
              <span className="text-base font-bold text-rose-600 font-mono">₹{tdsData.unmatched_tds_shortfall.toLocaleString("en-IN")}</span>
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase font-semibold">
                <tr>
                  <th className="px-4 py-3">Client Name / TAN</th>
                  <th className="px-4 py-3 text-right">Gross Billing (₹)</th>
                  <th className="px-4 py-3 text-right">TDS in Books (₹)</th>
                  <th className="px-4 py-3 text-right">TDS in 26AS (₹)</th>
                  <th className="px-4 py-3 text-center">Audit Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {tdsData.records.map((r: any, idx: number) => (
                  <tr key={idx} className="hover:bg-slate-50">
                    <td className="px-4 py-3">
                      <div className="font-bold text-slate-900">{r.client_name}</div>
                      <div className="font-mono text-[10px] text-slate-400">TAN: {r.client_tan} • Sec {r.section}</div>
                    </td>
                    <td className="px-4 py-3 text-right font-mono text-slate-700">₹{r.gross_amount_paid.toLocaleString("en-IN")}</td>
                    <td className="px-4 py-3 text-right font-mono text-slate-900 font-semibold">₹{r.tds_deducted_books.toLocaleString("en-IN")}</td>
                    <td className="px-4 py-3 text-right font-mono text-emerald-600 font-bold">₹{r.tds_in_26as.toLocaleString("en-IN")}</td>
                    <td className="px-4 py-3 text-center">
                      {r.status === "MATCHED" ? (
                        <span className="bg-emerald-100 text-emerald-800 text-[10px] font-bold px-2 py-0.5 rounded">MATCHED</span>
                      ) : (
                        <span className="bg-rose-100 text-rose-800 text-[10px] font-bold px-2 py-0.5 rounded">
                          MISSING ₹{r.variance.toLocaleString("en-IN")}
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 3: MSME Section 43B(h) Audit */}
      {activeTab === "msme" && msmeData && (
        <div className="space-y-4">
          <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-slate-900">Section 43B(h) MSME 45-Day Payment Audit</h2>
              <p className="text-xs text-slate-500">
                Mandatory screening under Section 15 of MSMED Act. Unpaid dues past 45 days are permanently disallowed in the current FY.
              </p>
            </div>
            <div className="text-right">
              <span className="text-xs text-slate-400 block">Total Addition to PGBP</span>
              <span className="text-base font-bold text-rose-600 font-mono">₹{msmeData.total_disallowed_amount.toLocaleString("en-IN")}</span>
            </div>
          </div>

          {msmeData.disallowed_invoices.length > 0 && (
            <div className="bg-rose-50 border border-rose-200 rounded-2xl p-5 space-y-3">
              <div className="flex items-center space-x-2 text-rose-800 text-xs font-bold uppercase">
                <ShieldAlert className="w-4 h-4" />
                <span>Overdue MSME Invoices Subject to Tax Disallowance</span>
              </div>
              <div className="bg-white rounded-xl border border-rose-200 p-3 text-xs divide-y divide-rose-100">
                {msmeData.disallowed_invoices.map((inv: any, idx: number) => (
                  <div key={idx} className="py-2.5 flex items-center justify-between">
                    <div>
                      <span className="font-bold text-slate-900">{inv.supplier_name}</span>
                      <span className="font-mono text-slate-500 ml-2">({inv.invoice_number})</span>
                      <div className="text-[11px] text-rose-700 mt-0.5">
                        Overdue by {inv.days_overdue} days (Statutory limit: 45 days) • {inv.remedy}
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="font-mono font-bold text-rose-600 text-sm">Disallowed: ₹{inv.disallowed_taxable_value.toLocaleString("en-IN")}</div>
                      <span className="text-[10px] text-slate-500">Tax Impact (31.2%): ₹{inv.tax_impact_at_30_pct.toLocaleString("en-IN")}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Tab 4: Domain AI Model on Vast Corpus */}
      {activeTab === "ai_model" && (
        <div className="space-y-6">
          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-base font-bold text-slate-900">PyTorch Multi-Task Model on Vast Indian Tax Corpus</h2>
                <p className="text-xs text-slate-500">
                  Trained on 500+ statutory clauses, Supreme Court tax judgments (Checkmate Services, Engineering Analysis), and CBDT circulars.
                </p>
              </div>
              <button
                onClick={handleTrainModel}
                disabled={training}
                className="px-4 py-2 bg-primary hover:bg-[#252875] text-white rounded-xl text-xs font-semibold transition shadow flex items-center space-x-2"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${training ? "animate-spin" : ""}`} />
                <span>{training ? "Training PyTorch Model..." : "Fine-Tune on Live Corpus"}</span>
              </button>
            </div>

            {trainingResult && (
              <div className="p-4 bg-emerald-50 rounded-xl border border-emerald-200 text-xs flex flex-wrap items-center justify-between gap-4">
                <div>
                  <span className="text-slate-500 block">Training Status</span>
                  <span className="font-bold text-emerald-800">{trainingResult.status} (15 Epochs)</span>
                </div>
                <div>
                  <span className="text-slate-500 block">Corpus Records</span>
                  <span className="font-bold text-slate-900 font-mono">{trainingResult.corpus_records_count} Verified Provisions</span>
                </div>
                <div>
                  <span className="text-slate-500 block">Validation Perplexity</span>
                  <span className="font-bold text-emerald-700 font-mono">{trainingResult.final_perplexity}</span>
                </div>
                <div>
                  <span className="text-slate-500 block">Accuracy</span>
                  <span className="font-bold text-emerald-700 font-mono">{trainingResult.accuracy_percent}%</span>
                </div>
              </div>
            )}

            {/* Test Input */}
            <div className="pt-2">
              <label className="text-xs font-semibold text-slate-700 block mb-1">
                Consult Financial Co-Pilot (Ask Any Statutory Query)
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={aiQuery}
                  onChange={(e) => setAiQuery(e.target.value)}
                  className="flex-1 border border-slate-300 rounded-xl px-4 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-primary"
                />
                <button
                  onClick={handleConsultAI}
                  disabled={aiLoading}
                  className="px-5 py-2 bg-slate-900 hover:bg-slate-800 text-white rounded-xl text-xs font-semibold transition shadow flex items-center space-x-1.5"
                >
                  <Bot className="w-3.5 h-3.5 text-accent" />
                  <span>{aiLoading ? "Consulting..." : "Analyze"}</span>
                </button>
              </div>
            </div>

            {aiResult && (
              <div className="mt-4 p-5 bg-slate-50 rounded-xl border border-slate-200 space-y-3 text-xs">
                <div className="flex items-center justify-between border-b border-slate-200 pb-2">
                  <span className="font-bold text-primary font-mono text-sm">
                    Predicted Section: {aiResult.prediction.predicted_section}
                  </span>
                  <span className={`px-2.5 py-0.5 rounded text-[10px] font-bold ${
                    aiResult.prediction.penalty_risk === "CRITICAL" ? "bg-rose-100 text-rose-800" : "bg-amber-100 text-amber-800"
                  }`}>
                    {aiResult.prediction.penalty_risk} PENALTY RISK
                  </span>
                </div>

                <div>
                  <span className="text-slate-500 font-medium block">Authoritative Citation:</span>
                  <span className="font-bold text-slate-900 mt-0.5 block">{aiResult.prediction.statutory_reference}</span>
                </div>

                <div className="bg-white p-3.5 rounded-lg border border-slate-200 text-slate-700 leading-relaxed">
                  {aiResult.prediction.context_summary}
                </div>

                <div className="text-[10px] text-slate-400 font-mono">
                  Grounding: {aiResult.corpus_trained_on} • Model: {aiResult.model_architecture}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
