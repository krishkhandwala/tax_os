"use client";

import React, { useState } from "react";
import {
  FileSpreadsheet,
  Download,
  FileCheck2,
  Calendar,
  Building,
  CheckCircle2,
  Printer
} from "lucide-react";
import { formatINR, formatDate } from "@/lib/formatters";
import { fetchApi } from "@/lib/api";

export default function ReportsPage() {
  const [reportType, setReportType] = useState("INCOME_TAX_COMPUTATION");
  const [financialYear, setFinancialYear] = useState("2024-25");
  const [loading, setLoading] = useState(false);
  const [generatedReport, setGeneratedReport] = useState<any>(null);

  async function handleGenerate() {
    setLoading(true);
    try {
      const res = await fetchApi<any>("/api/v1/reports/generate", {
        method: "POST",
        body: JSON.stringify({
          report_type: reportType,
          financial_year: financialYear,
        }),
      });
      setGeneratedReport(res);
    } catch (err) {
      console.error("Report generate error:", err);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6 pb-12">
      {/* Header */}
      <div className="pb-3 border-b border-slate-800 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <FileSpreadsheet className="w-5 h-5 text-emerald-400" />
            <span>Statutory Reports & Filing Statements</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Formal computation schedules, regime comparison statements, and audit reports formatted for CA sign-off.
          </p>
        </div>
      </div>

      {/* Report Generator Controls */}
      <div className="bg-slate-900 border border-slate-800 rounded-lg p-5">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1">Report Schedule</label>
            <select
              value={reportType}
              onChange={(e) => setReportType(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded p-2 text-xs text-slate-100 focus:outline-none focus:border-emerald-500"
            >
              <option value="INCOME_TAX_COMPUTATION">Statement of Total Income (ITR Computation)</option>
              <option value="OLD_VS_NEW_REGIME">Comparative Regime Analysis Schedule (Sec 115BAC)</option>
              <option value="GST_RECONCILIATION">GSTR-2B vs Purchase Register ITC Statement</option>
              <option value="AUDIT_RISK_REPORT">Comprehensive Tax Audit & Risk Finding Certificate</option>
            </select>
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1">Financial Year</label>
            <select
              value={financialYear}
              onChange={(e) => setFinancialYear(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded p-2 text-xs text-slate-100 focus:outline-none focus:border-emerald-500 font-mono"
            >
              <option value="2024-25">FY 2024-25 (AY 2025-26)</option>
              <option value="2025-26">FY 2025-26 (AY 2026-27)</option>
            </select>
          </div>

          <div className="flex items-end">
            <button
              onClick={handleGenerate}
              disabled={loading}
              className="w-full py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded text-xs font-semibold flex items-center justify-center space-x-1.5 transition-colors shadow-sm"
            >
              <FileCheck2 className="w-3.5 h-3.5" />
              <span>{loading ? "Compiling Report..." : "Generate Statement"}</span>
            </button>
          </div>
        </div>
      </div>

      {/* Generated Report Display */}
      {generatedReport && (
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-6 space-y-6 shadow-md print:bg-white print:text-black">
          {/* Statement Header */}
          <div className="border-b border-slate-800 pb-4 flex items-start justify-between">
            <div>
              <div className="text-[10px] uppercase font-semibold text-emerald-400 font-mono tracking-wider">
                Official Computation Statement
              </div>
              <h2 className="text-base font-bold text-white mt-1">{generatedReport.report_title}</h2>
              <div className="flex items-center space-x-4 text-xs text-slate-400 mt-1 font-mono">
                <span>Assessee: {generatedReport.organisation_name}</span>
                <span>•</span>
                <span>PAN: {generatedReport.pan}</span>
                <span>•</span>
                <span>Period: FY {generatedReport.financial_year}</span>
              </div>
            </div>

            <button
              onClick={() => window.print()}
              className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded text-xs font-medium flex items-center space-x-1.5 transition-colors"
            >
              <Printer className="w-3.5 h-3.5" />
              <span>Print / Export PDF</span>
            </button>
          </div>

          {/* Executive Summary */}
          <div className="bg-slate-950/60 p-4 rounded-md border border-slate-800 text-xs text-slate-300 leading-relaxed">
            <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-1">
              Statutory Basis & Executive Summary
            </span>
            {generatedReport.executive_summary}
          </div>

          {/* Report Data Table */}
          <div className="border border-slate-800 rounded-md overflow-hidden">
            <div className="bg-slate-950 p-3 border-b border-slate-800 text-xs font-semibold text-slate-200">
              Schedule Details
            </div>
            <div className="p-4 bg-slate-900 font-mono text-xs text-slate-300 space-y-2">
              <pre className="whitespace-pre-wrap">{JSON.stringify(generatedReport.report_data, null, 2)}</pre>
            </div>
          </div>

          {/* Verification & CA Signoff Footnote */}
          <div className="border-t border-slate-800 pt-4 flex flex-col md:flex-row md:items-center md:justify-between text-[11px] text-slate-500 gap-2">
            <div>{generatedReport.legal_certification_note}</div>
            <div className="font-mono">Generated: {new Date(generatedReport.generated_at).toLocaleString("en-IN")}</div>
          </div>
        </div>
      )}
    </div>
  );
}
