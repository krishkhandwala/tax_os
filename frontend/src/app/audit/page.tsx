"use client";

import React, { useState, useEffect } from "react";
import {
  ShieldAlert,
  AlertTriangle,
  CheckCircle2,
  Info,
  Filter,
  Play,
  FileText,
  Scale,
  ArrowRight,
  ExternalLink
} from "lucide-react";
import { formatINR } from "@/lib/formatters";
import { fetchApi } from "@/lib/api";

export default function TaxAuditPage() {
  const [findings, setFindings] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [severityFilter, setSeverityFilter] = useState("ALL");
  const [selectedFinding, setSelectedFinding] = useState<any>(null);

  async function loadFindings() {
    setLoading(true);
    try {
      const res = await fetchApi<any[]>("/api/v1/compliance/findings");
      setFindings(res);
      if (res.length > 0) setSelectedFinding(res[0]);
    } catch (err) {
      console.error("Audit findings error:", err);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadFindings();
  }, []);

  const filteredFindings = findings.filter((f) => {
    if (severityFilter !== "ALL" && f.severity !== severityFilter) return false;
    return true;
  });

  return (
    <div className="max-w-7xl mx-auto space-y-6 pb-12">
      {/* Header */}
      <div className="pb-3 border-b border-slate-800 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <ShieldAlert className="w-5 h-5 text-emerald-400" />
            <span>Tax Audit & Risk Intelligence Engine</span>
            <span className="text-[10px] bg-slate-800 border border-slate-700 text-slate-300 px-2 py-0.5 rounded font-mono font-medium">
              25+ Statutory Checks
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Explainable rule-based anomaly detection covering Section 269SS cash limits, 80C caps, TDS mismatches, and GST parity.
          </p>
        </div>

        <button
          onClick={loadFindings}
          disabled={loading}
          className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded text-xs font-semibold flex items-center space-x-1.5 shadow-sm transition-colors"
        >
          <Play className="w-3.5 h-3.5 fill-current" />
          <span>{loading ? "Evaluating..." : "Run Compliance Scan"}</span>
        </button>
      </div>

      {/* Severity Filter Strip */}
      <div className="flex items-center space-x-2 bg-slate-900 border border-slate-800 p-2.5 rounded-lg text-xs">
        <span className="text-slate-400 text-[11px] font-medium mr-2 flex items-center">
          <Filter className="w-3 h-3 mr-1" /> Severity Filter:
        </span>
        {["ALL", "CRITICAL", "HIGH", "MEDIUM", "INFORMATIONAL"].map((sev) => (
          <button
            key={sev}
            onClick={() => setSeverityFilter(sev)}
            className={`px-2.5 py-1 rounded text-[11px] font-medium transition-colors ${
              severityFilter === sev
                ? "bg-emerald-600 text-white font-semibold"
                : "bg-slate-800 text-slate-300 hover:bg-slate-750"
            }`}
          >
            {sev}
          </button>
        ))}
      </div>

      {/* Findings List & Detail Split View */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Findings List (5 Cols) */}
        <div className="lg:col-span-5 space-y-3">
          <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
            Detected Items ({filteredFindings.length})
          </div>

          <div className="space-y-2.5">
            {filteredFindings.map((f) => (
              <div
                key={f.id}
                onClick={() => setSelectedFinding(f)}
                className={`p-3.5 rounded-lg border text-xs cursor-pointer transition-colors ${
                  selectedFinding?.id === f.id
                    ? "bg-slate-850 border-emerald-500/60 shadow-sm"
                    : "bg-slate-900 border-slate-800 hover:bg-slate-850/60"
                }`}
              >
                <div className="flex items-center justify-between mb-1.5">
                  <span className={`px-1.5 py-0.5 rounded text-[10px] font-mono font-semibold ${
                    f.severity === "CRITICAL"
                      ? "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                      : f.severity === "HIGH"
                      ? "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                      : "bg-blue-500/10 text-blue-400 border border-blue-500/20"
                  }`}>
                    {f.severity}
                  </span>
                  <span className="font-mono text-[10px] text-slate-400">{f.rule_code}</span>
                </div>
                <h4 className="font-semibold text-slate-200 text-xs mb-1">{f.title}</h4>
                <p className="text-[11px] text-slate-400 line-clamp-2 leading-relaxed">{f.description}</p>
                <div className="flex items-center justify-between text-[10px] text-slate-500 pt-2 border-t border-slate-800/80 mt-2 font-mono">
                  <span>Section: {f.statutory_section || "General"}</span>
                  <span className="text-emerald-400 font-medium">{f.status}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Finding Remediation & Evidence Panel (7 Cols) */}
        <div className="lg:col-span-7 bg-slate-900 border border-slate-800 rounded-lg p-5">
          {selectedFinding ? (
            <div className="space-y-5">
              <div className="border-b border-slate-800 pb-3">
                <div className="flex items-center space-x-2 mb-1.5">
                  <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-semibold ${
                    selectedFinding.severity === "CRITICAL"
                      ? "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                      : "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                  }`}>
                    {selectedFinding.severity} RISK
                  </span>
                  <span className="text-xs font-mono text-slate-400">Rule: {selectedFinding.rule_code}</span>
                </div>
                <h3 className="text-base font-bold text-white tracking-tight">{selectedFinding.title}</h3>
                <p className="text-xs text-slate-400 mt-1 leading-relaxed">{selectedFinding.description}</p>
              </div>

              {/* Statutory Section Reference */}
              <div className="p-3 bg-slate-950/60 rounded border border-slate-800 flex items-center justify-between">
                <div>
                  <span className="text-[10px] uppercase font-semibold text-slate-400 block tracking-wider">Governing Statute</span>
                  <span className="text-xs font-bold text-emerald-400 font-mono">{selectedFinding.statutory_section}</span>
                </div>
                <span className="text-[11px] text-slate-400 font-mono">FY {selectedFinding.financial_year}</span>
              </div>

              {/* Supporting Evidence */}
              <div>
                <span className="text-[10px] uppercase font-semibold text-slate-400 block tracking-wider mb-2">
                  Supporting Audit Evidence
                </span>
                <div className="bg-slate-950/40 p-3 rounded border border-slate-800 text-xs font-mono text-slate-300">
                  <pre className="whitespace-pre-wrap">{JSON.stringify(selectedFinding.supporting_evidence, null, 2)}</pre>
                </div>
              </div>

              {/* Step-by-Step CA Remediation Protocol */}
              <div className="bg-emerald-950/15 border border-emerald-800/40 rounded-lg p-4">
                <h4 className="text-xs font-semibold text-emerald-400 flex items-center space-x-1.5 mb-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span>Recommended Remediation & Corrective Action</span>
                </h4>
                <p className="text-xs text-slate-200 leading-relaxed font-medium">
                  {selectedFinding.remediation_protocol}
                </p>
              </div>
            </div>
          ) : (
            <div className="p-12 text-center text-slate-500 text-xs">
              Select an audit finding on the left to inspect evidence and CA remediation instructions.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
