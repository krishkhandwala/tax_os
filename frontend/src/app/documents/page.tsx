"use client";

import React, { useState, useEffect } from "react";
import {
  FileText,
  Upload,
  CheckCircle2,
  AlertTriangle,
  FileCheck,
  ShieldAlert,
  ArrowRight,
  Eye,
  FileSpreadsheet
} from "lucide-react";
import { formatINR } from "@/lib/formatters";
import { fetchApi } from "@/lib/api";

export default function DocumentIntelligencePage() {
  const [documents, setDocuments] = useState<any[]>([]);
  const [crossVal, setCrossVal] = useState<any>(null);
  const [uploading, setUploading] = useState(false);
  const [selectedDoc, setSelectedDoc] = useState<any>(null);

  async function loadData() {
    try {
      const [docs, recon] = await Promise.all([
        fetchApi<any[]>("/api/v1/documents/").catch(() => []),
        fetchApi<any>("/api/v1/documents/cross-validate", { method: "POST" }).catch(() => null),
      ]);
      setDocuments(docs);
      setCrossVal(recon);
      if (docs.length > 0) setSelectedDoc(docs[0]);
    } catch (err) {
      console.error("Document data error:", err);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  async function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("doc_type", "FORM_16");
      formData.append("financial_year", "2024-25");

      const res = await fetchApi<any>("/api/v1/documents/upload", {
        method: "POST",
        body: formData,
      });

      setDocuments((prev) => [res, ...prev]);
      setSelectedDoc(res);
      // Reload cross-validation matrix
      const recon = await fetchApi<any>("/api/v1/documents/cross-validate", { method: "POST" });
      setCrossVal(recon);
    } catch (err) {
      console.error("Upload error:", err);
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="max-w-7xl mx-auto space-y-6 pb-12">
      {/* Header */}
      <div className="pb-3 border-b border-slate-800 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <FileText className="w-5 h-5 text-emerald-400" />
            <span>Document Intelligence & Cross-Validation Matrix</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Automated entity extraction for Form 16, 26AS, and AIS with multi-document cross-reconciliation.
          </p>
        </div>

        {/* Upload Button */}
        <label className="cursor-pointer px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded text-xs font-semibold flex items-center space-x-1.5 shadow-sm transition-colors">
          <Upload className="w-3.5 h-3.5" />
          <span>{uploading ? "Extracting..." : "Upload Tax Document"}</span>
          <input
            type="file"
            onChange={handleFileUpload}
            disabled={uploading}
            className="hidden"
            accept=".pdf,.xlsx,.csv,.txt,.png,.jpg"
          />
        </label>
      </div>

      {/* Cross-Document Reconciliation Matrix Strip */}
      {crossVal && (
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-semibold text-white flex items-center space-x-2">
                <FileCheck className="w-4 h-4 text-emerald-400" />
                <span>Form 16 vs Form 26AS vs AIS Cross-Reconciliation Matrix</span>
              </h3>
              <p className="text-xs text-slate-400 mt-0.5">
                Detects salary and TDS mismatches before filing to prevent Section 143(1)(a) adjustments
              </p>
            </div>
            <span className={`text-xs px-2.5 py-1 rounded font-mono font-bold ${
              crossVal.overall_match_status === "HEALTHY"
                ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                : "bg-amber-500/10 text-amber-400 border border-amber-500/20"
            }`}>
              Status: {crossVal.overall_match_status}
            </span>
          </div>

          <div className="overflow-x-auto border border-slate-800 rounded-md">
            <table className="w-full text-xs">
              <thead>
                <tr className="bg-slate-950 text-slate-400 border-b border-slate-800 text-left text-[11px]">
                  <th className="p-3 font-semibold">Parameter</th>
                  <th className="p-3 font-semibold">Source Doc A</th>
                  <th className="p-3 font-semibold text-right">Value A</th>
                  <th className="p-3 font-semibold">Source Doc B</th>
                  <th className="p-3 font-semibold text-right">Value B</th>
                  <th className="p-3 font-semibold text-right">Variance</th>
                  <th className="p-3 font-semibold text-center">Status</th>
                  <th className="p-3 font-semibold">Audit Finding & Explanation</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono">
                {crossVal.items.map((item: any, i: number) => (
                  <tr key={i} className="hover:bg-slate-800/40">
                    <td className="p-3 font-sans font-semibold text-slate-200">{item.parameter}</td>
                    <td className="p-3 text-slate-400 text-[11px]">{item.source_doc_a}</td>
                    <td className="p-3 text-right text-slate-200">{formatINR(item.value_a)}</td>
                    <td className="p-3 text-slate-400 text-[11px]">{item.source_doc_b}</td>
                    <td className="p-3 text-right text-slate-200">{formatINR(item.value_b)}</td>
                    <td className={`p-3 text-right font-bold ${
                      item.variance === 0 ? "text-emerald-400" : "text-rose-400"
                    }`}>
                      {formatINR(item.variance)}
                    </td>
                    <td className="p-3 text-center">
                      <span className={`inline-block px-2 py-0.5 rounded text-[10px] font-medium ${
                        item.status === "MATCHED"
                          ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                          : "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                      }`}>
                        {item.status}
                      </span>
                    </td>
                    <td className="p-3 font-sans text-[11px] text-slate-300 max-w-xs">{item.explanation}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Document Vault & Extracted Fields Split View */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Document Vault List (5 Cols) */}
        <div className="lg:col-span-5 bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-3">
          <div className="flex items-center justify-between pb-2 border-b border-slate-800">
            <h3 className="text-xs font-semibold text-slate-200 uppercase tracking-wider">
              Secure Document Vault
            </h3>
            <span className="text-[10px] bg-slate-800 text-slate-400 px-1.5 py-0.5 rounded font-mono">
              {documents.length} Files
            </span>
          </div>

          <div className="space-y-2 max-h-[500px] overflow-y-auto">
            {documents.map((doc) => (
              <div
                key={doc.id}
                onClick={() => setSelectedDoc(doc)}
                className={`p-3 rounded border text-xs cursor-pointer transition-colors ${
                  selectedDoc?.id === doc.id
                    ? "bg-slate-800 border-emerald-500/50 text-white"
                    : "bg-slate-950/40 border-slate-800 text-slate-300 hover:bg-slate-800/60"
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="font-semibold text-slate-200 truncate">{doc.filename}</span>
                  <span className="text-[10px] bg-slate-800 border border-slate-700 px-1.5 py-0.5 rounded font-mono text-emerald-400">
                    {doc.doc_type}
                  </span>
                </div>
                <div className="flex items-center justify-between text-[10px] text-slate-400 font-mono mt-1.5">
                  <span>Confidence: {(doc.confidence_score * 100).toFixed(0)}%</span>
                  <span>SHA256: {doc.checksum_sha256?.substring(0, 10)}...</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Extracted Fields Detail (7 Cols) */}
        <div className="lg:col-span-7 bg-slate-900 border border-slate-800 rounded-lg p-5">
          {selectedDoc ? (
            <div className="space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div>
                  <h3 className="text-sm font-semibold text-white">{selectedDoc.filename}</h3>
                  <p className="text-xs text-slate-400 mt-0.5">{selectedDoc.summary}</p>
                </div>
                <span className="text-xs font-mono px-2 py-0.5 bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 rounded">
                  {selectedDoc.extraction_status}
                </span>
              </div>

              {/* Extracted Key-Value Table */}
              <div>
                <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                  Extracted Field Values & Lineage
                </span>
                <div className="border border-slate-800 rounded-md overflow-hidden">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="bg-slate-950 text-slate-400 text-left text-[11px] border-b border-slate-800">
                        <th className="p-2.5 font-medium">Field Parameter</th>
                        <th className="p-2.5 font-medium text-right">Extracted Value</th>
                        <th className="p-2.5 font-medium text-center">Confidence</th>
                        <th className="p-2.5 font-medium text-center">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60 font-mono">
                      {selectedDoc.extracted_fields?.map((f: any, i: number) => (
                        <tr key={i} className="hover:bg-slate-800/30">
                          <td className="p-2.5 font-sans text-slate-300 font-medium">{f.field_key}</td>
                          <td className="p-2.5 text-right font-semibold text-slate-200">
                            {isNaN(Number(f.field_value)) ? f.field_value : formatINR(Number(f.field_value))}
                          </td>
                          <td className="p-2.5 text-center text-[10px] text-emerald-400">
                            {(f.confidence * 100).toFixed(0)}%
                          </td>
                          <td className="p-2.5 text-center">
                            <span className="text-[10px] px-1.5 py-0.5 bg-slate-800 text-slate-300 rounded">
                              Auto-Parsed
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          ) : (
            <div className="p-12 text-center text-slate-500 text-xs">
              Select a document from the left vault to inspect parsed entities.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
