"use client";

import React, { useState, useEffect } from "react";
import {
  Briefcase,
  Upload,
  FileSpreadsheet,
  Download,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Plus,
  Mail,
  Copy,
  Check,
  Building2,
  ShieldAlert,
  Clock,
  FileJson,
  Play
} from "lucide-react";

const API_BASE = "http://127.0.0.1:8000/api/v1";

export default function CAFirmWorkbenchPage() {
  const [clients, setClients] = useState<any[]>([]);
  const [selectedClientId, setSelectedClientId] = useState<string>("CLI-APEX-001");
  const [showAddClient, setShowAddClient] = useState<boolean>(false);
  const [newClient, setNewClient] = useState({ name: "", gstin: "", pan: "", entity_type: "Private Limited" });

  const [purchaseFile, setPurchaseFile] = useState<File | null>(null);
  const [gstr2bFile, setGstr2bFile] = useState<File | null>(null);
  const [tolerance, setTolerance] = useState<number>(10);
  const [auditData, setAuditData] = useState<any>(null);
  const [tds26asData, setTds26asData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const [activeTab, setActiveTab] = useState<string>("action");
  const [copiedVendor, setCopiedVendor] = useState<string | null>(null);

  const fetchClientsAndAudit = async (clientId: string) => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const [cliRes, audRes, tdsRes] = await Promise.all([
        fetch(`${API_BASE}/ca/clients`).then(r => r.json()),
        fetch(`${API_BASE}/ca/audit/${clientId}`).then(r => r.json()),
        fetch(`${API_BASE}/finance/reconcile-26as`).then(r => r.json()).catch(() => null)
      ]);
      setClients(cliRes.clients || []);
      setAuditData(audRes);
      setTds26asData(tdsRes);
    } catch (e) {
      setErrorMsg("Unable to connect to TaxOS backend on port 8000.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchClientsAndAudit(selectedClientId);
  }, [selectedClientId]);

  const handleRunFileAudit = async () => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const formData = new FormData();
      formData.append("client_id", selectedClientId);
      formData.append("tolerance", String(tolerance));
      if (purchaseFile) formData.append("purchase_file", purchaseFile);
      if (gstr2bFile) formData.append("gstr2b_file", gstr2bFile);

      const res = await fetch(`${API_BASE}/ca/reconcile-files`, {
        method: "POST",
        body: formData
      });
      const data = await res.json();
      if (!res.ok) {
        setErrorMsg(data.detail || "File parsing failed.");
      } else {
        setAuditData(data);
        setActiveTab("action");
      }
    } catch (e) {
      setErrorMsg(String(e));
    } finally {
      setLoading(false);
    }
  };

  const handleAddClient = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/ca/clients`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newClient)
      });
      const data = await res.json();
      if (res.ok && data.client) {
        setShowAddClient(false);
        setNewClient({ name: "", gstin: "", pan: "", entity_type: "Private Limited" });
        setSelectedClientId(data.client.client_id);
      } else {
        setErrorMsg(data.detail || "Check GSTIN (15 chars) & PAN (10 chars).");
      }
    } catch (err) {
      setErrorMsg(String(err));
    }
  };

  const handleCopyEmail = (vendorGstin: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedVendor(vendorGstin);
    setTimeout(() => setCopiedVendor(null), 2500);
  };

  const summary = auditData?.summary || {};
  const activeClient = auditData?.client || clients.find(c => c.client_id === selectedClientId);

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* CA CLIENT WORKSPACE HEADER */}
      <div className="bg-gradient-to-r from-[#141544] via-[#1C1E5D] to-[#2E2D8E] rounded-2xl p-6 text-white shadow-lg flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="bg-accent/20 text-accent border border-accent/40 text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase">
              CA Firm Workbench
            </span>
            <span className="text-xs text-slate-300 font-mono">
              Excel (.xlsx/.csv) + Official GSTN GSTR-2B (.json) Ready
            </span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight mt-1">
            Client Monthly Compliance & Reconciliation
          </h1>
          <p className="text-xs text-slate-300 max-w-2xl mt-1">
            Drop a client&apos;s Tally Purchase Register Excel and GSTR-2B JSON/Excel. Get instant 16(2)(aa) ITC matching,
            MSME 43B(h) overdue alerts, missing TDS 40(a)(ia) flags, and a 5-tab Partner Working Paper (.xlsx).
          </p>
        </div>

        {/* Client Selector & Working Paper Download */}
        <div className="flex flex-wrap items-center gap-2.5">
          <div className="flex items-center bg-[#141544] border border-[#3E3CBA] rounded-xl px-3 py-1.5 gap-2">
            <Building2 className="w-4 h-4 text-accent" />
            <select
              value={selectedClientId}
              onChange={(e) => setSelectedClientId(e.target.value)}
              className="bg-transparent text-white text-xs font-bold focus:outline-none cursor-pointer"
            >
              {clients.map(c => (
                <option key={c.client_id} value={c.client_id} className="text-slate-900">
                  {c.name} ({c.gstin})
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={() => setShowAddClient(!showAddClient)}
            className="bg-white/10 hover:bg-white/20 text-white px-3 py-2 rounded-xl text-xs font-bold flex items-center gap-1 transition"
          >
            <Plus className="w-3.5 h-3.5" /> Add Client
          </button>

          <a
            href={`${API_BASE}/ca/export-working-paper/${selectedClientId}`}
            className="bg-accent hover:bg-emerald-600 text-white px-4 py-2 rounded-xl text-xs font-bold flex items-center gap-1.5 shadow-md transition"
          >
            <Download className="w-4 h-4" /> Export Working Paper (.xlsx)
          </a>
        </div>
      </div>

      {/* ADD NEW CLIENT DRAWER */}
      {showAddClient && (
        <form onSubmit={handleAddClient} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm grid grid-cols-1 md:grid-cols-5 gap-3 items-end">
          <div className="md:col-span-2">
            <label className="text-[11px] font-bold text-slate-600 block mb-1">Client Legal Name</label>
            <input required value={newClient.name} onChange={e => setNewClient({ ...newClient, name: e.target.value })}
              placeholder="e.g. Mehta Textiles Pvt Ltd" className="w-full px-3 py-2 text-xs border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="text-[11px] font-bold text-slate-600 block mb-1">15-Digit GSTIN</label>
            <input required minLength={15} maxLength={15} value={newClient.gstin} onChange={e => setNewClient({ ...newClient, gstin: e.target.value.toUpperCase() })}
              placeholder="27AAACM1234A1Z5" className="w-full px-3 py-2 text-xs border border-slate-300 rounded-lg font-mono" />
          </div>
          <div>
            <label className="text-[11px] font-bold text-slate-600 block mb-1">10-Digit PAN</label>
            <input required minLength={10} maxLength={10} value={newClient.pan} onChange={e => setNewClient({ ...newClient, pan: e.target.value.toUpperCase() })}
              placeholder="AAACM1234A" className="w-full px-3 py-2 text-xs border border-slate-300 rounded-lg font-mono" />
          </div>
          <button type="submit" className="bg-[#1C1E5D] text-white px-4 py-2 rounded-lg text-xs font-bold hover:bg-[#2E2D8E]">
            Save Client
          </button>
        </form>
      )}

      {errorMsg && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-xl text-xs font-medium flex items-center justify-between">
          <span>{errorMsg}</span>
          <button onClick={() => setErrorMsg(null)} className="font-bold">Dismiss</button>
        </div>
      )}

      {/* REAL EXCEL & GSTR-2B UPLOAD ZONE */}
      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-4">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 border-b border-slate-100 pb-3">
          <div>
            <h2 className="text-sm font-bold text-[#1C1E5D] flex items-center gap-2">
              <Upload className="w-4 h-4 text-accent" /> Upload Client Files for {activeClient?.name || "Selected Client"}
            </h2>
            <p className="text-[11px] text-slate-500">
              Auto-detects Tally/Zoho headers (even with title rows), normalizes invoice numbers (e.g. INV/24-25/001 ↔ 001), and flags MSME/TDS risks.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <a
              href={`${API_BASE}/ca/sample-files/purchase-register.xlsx`}
              className="text-[11px] bg-slate-100 hover:bg-slate-200 text-slate-700 px-3 py-1.5 rounded-lg font-bold flex items-center gap-1 transition"
            >
              <FileSpreadsheet className="w-3.5 h-3.5 text-emerald-700" /> Sample Tally Excel
            </a>
            <a
              href={`${API_BASE}/ca/sample-files/gstr2b.json`}
              className="text-[11px] bg-slate-100 hover:bg-slate-200 text-slate-700 px-3 py-1.5 rounded-lg font-bold flex items-center gap-1 transition"
            >
              <FileJson className="w-3.5 h-3.5 text-indigo-700" /> Sample GSTR-2B JSON
            </a>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-center">
          {/* File 1: Purchase Register */}
          <label className="border-2 border-dashed border-slate-300 hover:border-[#1C1E5D] rounded-xl p-4 cursor-pointer transition bg-slate-50/60 flex items-center gap-3">
            <FileSpreadsheet className="w-7 h-7 text-emerald-600 shrink-0" />
            <div className="min-w-0">
              <div className="text-xs font-bold text-[#1C1E5D]">1. Purchase Register (.xlsx / .csv)</div>
              <div className="text-[11px] text-slate-500 truncate">
                {purchaseFile ? purchaseFile.name : "Click to upload Tally / Zoho / Excel dump"}
              </div>
            </div>
            <input
              type="file"
              accept=".xlsx,.xlsm,.csv"
              className="hidden"
              onChange={(e) => setPurchaseFile(e.target.files?.[0] || null)}
            />
          </label>

          {/* File 2: GSTR-2B */}
          <label className="border-2 border-dashed border-slate-300 hover:border-[#1C1E5D] rounded-xl p-4 cursor-pointer transition bg-slate-50/60 flex items-center gap-3">
            <FileJson className="w-7 h-7 text-indigo-600 shrink-0" />
            <div className="min-w-0">
              <div className="text-xs font-bold text-[#1C1E5D]">2. GSTR-2B (.json / .xlsx / .csv)</div>
              <div className="text-[11px] text-slate-500 truncate">
                {gstr2bFile ? gstr2bFile.name : "Click to upload GST Portal 2B JSON or Excel"}
              </div>
            </div>
            <input
              type="file"
              accept=".json,.xlsx,.xlsm,.csv"
              className="hidden"
              onChange={(e) => setGstr2bFile(e.target.files?.[0] || null)}
            />
          </label>

          {/* Controls */}
          <div className="flex flex-col gap-2">
            <div className="flex items-center justify-between text-xs">
              <span className="text-slate-500 font-medium">Rounding Tolerance (₹):</span>
              <input
                type="number"
                value={tolerance}
                onChange={(e) => setTolerance(Number(e.target.value))}
                className="w-20 px-2 py-1 border border-slate-300 rounded-lg text-xs font-mono text-right"
              />
            </div>
            <button
              onClick={handleRunFileAudit}
              disabled={loading}
              className="w-full bg-[#1C1E5D] hover:bg-[#2E2D8E] text-white py-2.5 rounded-xl text-xs font-bold flex items-center justify-center gap-2 shadow-sm transition disabled:opacity-50"
            >
              <Play className="w-3.5 h-3.5 fill-white" />
              {loading ? "Parsing & Auditing..." : (purchaseFile || gstr2bFile ? "Run 3-in-1 Audit on Uploaded Files" : "Re-Run Audit")}
            </button>
          </div>
        </div>

        {auditData?.upload_metadata && (auditData.upload_metadata.purchase_file || auditData.upload_metadata.gstr2b_file) && (
          <div className="text-[11px] font-mono bg-emerald-50 text-emerald-800 px-3 py-2 rounded-lg border border-emerald-200">
            Parsed Live Files —{" "}
            {auditData.upload_metadata.purchase_file && (
              <span>Books: {auditData.upload_metadata.purchase_file.filename} ({auditData.upload_metadata.purchase_file.record_count} rows, header row #{auditData.upload_metadata.purchase_file.detected_header_row}) • </span>
            )}
            {auditData.upload_metadata.gstr2b_file && (
              <span>2B: {auditData.upload_metadata.gstr2b_file.filename} ({auditData.upload_metadata.gstr2b_file.record_count} rows, {auditData.upload_metadata.gstr2b_file.format})</span>
            )}
          </div>
        )}
      </div>

      {/* 4 CA KPI SUMMARY CARDS */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-xs text-slate-500 font-semibold">
            <span>Safe ITC for GSTR-3B</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="text-2xl font-bold text-emerald-700 font-mono mt-1">
            ₹{(summary.eligible_itc_claimable || 0).toLocaleString("en-IN")}
          </div>
          <div className="text-[11px] text-slate-400 mt-1">
            {summary.matched_count || 0} matched of {summary.total_books_invoices || 0} book bills
          </div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-xs text-slate-500 font-semibold">
            <span>Blocked / At-Risk ITC</span>
            <XCircle className="w-4 h-4 text-red-600" />
          </div>
          <div className="text-2xl font-bold text-red-600 font-mono mt-1">
            ₹{(summary.blocked_or_at_risk_itc || 0).toLocaleString("en-IN")}
          </div>
          <div className="text-[11px] text-slate-400 mt-1">
            {summary.missing_in_2b_count || 0} missing in 2B • {summary.mismatched_count || 0} variance
          </div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-xs text-slate-500 font-semibold">
            <span>MSME 43B(h) Exposure</span>
            <Clock className="w-4 h-4 text-amber-600" />
          </div>
          <div className="text-2xl font-bold text-amber-700 font-mono mt-1">
            ₹{(summary.msme_disallowed_amount || 0).toLocaleString("en-IN")}
          </div>
          <div className="text-[11px] text-slate-400 mt-1">
            {summary.msme_43bh_flag_count || 0} MSME bills &gt; 45 days / due soon
          </div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-xs text-slate-500 font-semibold">
            <span>Missing TDS 40(a)(ia)</span>
            <ShieldAlert className="w-4 h-4 text-purple-600" />
          </div>
          <div className="text-2xl font-bold text-purple-700 font-mono mt-1">
            ₹{(summary.tds_40a_ia_disallowance || 0).toLocaleString("en-IN")}
          </div>
          <div className="text-[11px] text-slate-400 mt-1">
            {summary.tds_risk_flag_count || 0} expense bills missing TDS
          </div>
        </div>
      </div>

      {/* CA AUDIT TABS */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="flex flex-wrap border-b border-slate-200 bg-slate-50/70 px-4 pt-3 gap-5 text-xs font-bold">
          {[
            { id: "action", label: `Action Required (${(summary.missing_in_2b_count || 0) + (summary.mismatched_count || 0)})` },
            { id: "missing_books", label: `Missing in Books (${summary.missing_in_books_count || 0})` },
            { id: "matched", label: `Matched Safe ITC (${summary.matched_count || 0})` },
            { id: "msme_tds", label: `MSME 43B(h) & TDS Flags (${(summary.msme_43bh_flag_count || 0) + (summary.tds_risk_flag_count || 0)})` },
            { id: "26as", label: "Form 26AS TDS Matcher" }
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`pb-3 transition ${
                activeTab === tab.id
                  ? "border-b-2 border-accent text-[#1C1E5D] font-extrabold"
                  : "text-slate-500 hover:text-slate-800"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="p-5">
          {/* TAB 1: ACTION REQUIRED + VENDOR FOLLOW-UPS */}
          {activeTab === "action" && (
            <div className="space-y-6">
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50 text-slate-500 font-mono text-[11px] border-b border-slate-200">
                    <tr>
                      <th className="py-2.5 px-3">Invoice No</th>
                      <th className="py-2.5 px-3">Supplier & GSTIN</th>
                      <th className="py-2.5 px-3 text-right">Books GST</th>
                      <th className="py-2.5 px-3 text-right">2B GST</th>
                      <th className="py-2.5 px-3 text-right">At Risk</th>
                      <th className="py-2.5 px-3">Status</th>
                      <th className="py-2.5 px-3">CA Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {[...(auditData?.missing_in_2b || []), ...(auditData?.mismatched || [])].map((row: any, idx: number) => (
                      <tr key={idx} className="hover:bg-slate-50">
                        <td className="py-2.5 px-3 font-mono font-bold text-[#1C1E5D]">{row.invoice_number}</td>
                        <td className="py-2.5 px-3">
                          <div className="font-semibold text-slate-800">{row.supplier_name}</div>
                          <div className="text-[10px] font-mono text-slate-400">{row.supplier_gstin}</div>
                        </td>
                        <td className="py-2.5 px-3 text-right font-mono">₹{row.books_tax?.toLocaleString("en-IN")}</td>
                        <td className="py-2.5 px-3 text-right font-mono">₹{row.twob_tax?.toLocaleString("en-IN")}</td>
                        <td className="py-2.5 px-3 text-right font-mono font-bold text-red-600">₹{row.variance?.toLocaleString("en-IN")}</td>
                        <td className="py-2.5 px-3">
                          <span className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold ${
                            row.status === "MISSING_IN_GSTR_2B" ? "bg-red-100 text-red-700" : "bg-amber-100 text-amber-800"
                          }`}>
                            {row.status}
                          </span>
                        </td>
                        <td className="py-2.5 px-3 text-[11px] text-slate-600">{row.statutory_note}</td>
                      </tr>
                    ))}
                    {((auditData?.missing_in_2b?.length || 0) + (auditData?.mismatched?.length || 0)) === 0 && (
                      <tr><td colSpan={7} className="py-8 text-center text-slate-400">Zero discrepancies found! All invoices match GSTR-2B.</td></tr>
                    )}
                  </tbody>
                </table>
              </div>

              {/* 1-Click Vendor Follow-Up Emails */}
              {(auditData?.vendor_followups?.length || 0) > 0 && (
                <div className="space-y-3 pt-4 border-t border-slate-100">
                  <h3 className="text-xs font-bold text-[#1C1E5D] flex items-center gap-1.5">
                    <Mail className="w-4 h-4 text-accent" /> Ready-to-Send Vendor Follow-Up Notices (Grouped by GSTIN)
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {auditData.vendor_followups.map((vf: any, idx: number) => (
                      <div key={idx} className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-2">
                        <div className="flex items-center justify-between">
                          <div>
                            <span className="text-xs font-bold text-[#1C1E5D]">{vf.supplier_name}</span>
                            <span className="text-[10px] font-mono text-slate-400 block">{vf.supplier_gstin} • {vf.invoice_count} bill(s)</span>
                          </div>
                          <button
                            onClick={() => handleCopyEmail(vf.supplier_gstin, vf.email_draft)}
                            className="bg-white hover:bg-slate-100 border border-slate-300 px-3 py-1.5 rounded-lg text-[11px] font-bold flex items-center gap-1"
                          >
                            {copiedVendor === vf.supplier_gstin ? <><Check className="w-3.5 h-3.5 text-emerald-600" /> Copied</> : <><Copy className="w-3.5 h-3.5" /> Copy Email</>}
                          </button>
                        </div>
                        <pre className="text-[10px] text-slate-600 whitespace-pre-wrap bg-white p-2.5 rounded-lg border border-slate-200 max-h-36 overflow-y-auto font-sans">
                          {vf.email_draft}
                        </pre>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* TAB 2: MISSING IN BOOKS (2B ONLY) */}
          {activeTab === "missing_books" && (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-slate-500 font-mono text-[11px] border-b border-slate-200">
                  <tr>
                    <th className="py-2.5 px-3">2B Invoice No</th>
                    <th className="py-2.5 px-3">Date</th>
                    <th className="py-2.5 px-3">Supplier & GSTIN</th>
                    <th className="py-2.5 px-3 text-right">2B Taxable</th>
                    <th className="py-2.5 px-3 text-right">2B GST</th>
                    <th className="py-2.5 px-3">CA Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {(auditData?.missing_in_books || []).map((row: any, idx: number) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="py-2.5 px-3 font-mono font-bold text-[#1C1E5D]">{row.invoice_number}</td>
                      <td className="py-2.5 px-3 font-mono">{row.invoice_date}</td>
                      <td className="py-2.5 px-3">
                        <div className="font-semibold">{row.supplier_name}</div>
                        <div className="text-[10px] font-mono text-slate-400">{row.supplier_gstin}</div>
                      </td>
                      <td className="py-2.5 px-3 text-right font-mono">₹{row.twob_taxable?.toLocaleString("en-IN")}</td>
                      <td className="py-2.5 px-3 text-right font-mono font-bold text-indigo-700">₹{row.twob_tax?.toLocaleString("en-IN")}</td>
                      <td className="py-2.5 px-3 text-[11px] text-slate-600">{row.statutory_note}</td>
                    </tr>
                  ))}
                  {(auditData?.missing_in_books?.length || 0) === 0 && (
                    <tr><td colSpan={6} className="py-8 text-center text-slate-400">All GSTR-2B invoices are already recorded in Books.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          )}

          {/* TAB 3: MATCHED SAFE ITC */}
          {activeTab === "matched" && (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-slate-500 font-mono text-[11px] border-b border-slate-200">
                  <tr>
                    <th className="py-2.5 px-3">Books Inv No</th>
                    <th className="py-2.5 px-3">2B Inv No</th>
                    <th className="py-2.5 px-3">Supplier & GSTIN</th>
                    <th className="py-2.5 px-3 text-right">Books GST</th>
                    <th className="py-2.5 px-3 text-right">2B GST</th>
                    <th className="py-2.5 px-3">Match Method</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {(auditData?.matched || []).map((row: any, idx: number) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="py-2.5 px-3 font-mono font-bold text-[#1C1E5D]">{row.invoice_number}</td>
                      <td className="py-2.5 px-3 font-mono text-slate-600">{row.twob_invoice_number}</td>
                      <td className="py-2.5 px-3">
                        <div className="font-semibold">{row.supplier_name}</div>
                        <div className="text-[10px] font-mono text-slate-400">{row.supplier_gstin}</div>
                      </td>
                      <td className="py-2.5 px-3 text-right font-mono">₹{row.books_tax?.toLocaleString("en-IN")}</td>
                      <td className="py-2.5 px-3 text-right font-mono text-emerald-700 font-bold">₹{row.twob_tax?.toLocaleString("en-IN")}</td>
                      <td className="py-2.5 px-3">
                        <span className="text-[10px] font-mono bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded font-bold">
                          {row.match_method}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* TAB 4: MSME 43B(h) & TDS 40(a)(ia) FLAGS */}
          {activeTab === "msme_tds" && (
            <div className="space-y-6">
              <div>
                <h3 className="text-xs font-bold text-amber-800 mb-2">Section 43B(h) MSME Overdue Payables</h3>
                <div className="overflow-x-auto border border-slate-200 rounded-xl">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-amber-50 text-amber-900 font-mono text-[11px]">
                      <tr>
                        <th className="py-2 px-3">Invoice No</th>
                        <th className="py-2 px-3">MSME Supplier</th>
                        <th className="py-2 px-3">Days Elapsed</th>
                        <th className="py-2 px-3 text-right">Amount</th>
                        <th className="py-2 px-3">Status & Note</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {(auditData?.msme_43bh_flags || []).map((m: any, idx: number) => (
                        <tr key={idx}>
                          <td className="py-2 px-3 font-mono font-bold">{m.invoice_number}</td>
                          <td className="py-2 px-3 font-semibold">{m.supplier_name}</td>
                          <td className="py-2 px-3 font-mono text-red-600 font-bold">{m.days_outstanding} days</td>
                          <td className="py-2 px-3 text-right font-mono">₹{m.payable_amount?.toLocaleString("en-IN")}</td>
                          <td className="py-2 px-3 text-[11px] space-y-1">
                            <div>{m.note}</div>
                            {m.graph_path && m.graph_path.length > 0 && (
                              <div className="flex flex-wrap items-center gap-1.5 text-[10px] font-mono">
                                <span className="bg-amber-100 text-amber-900 px-1.5 py-0.5 rounded font-bold">
                                  Graph: {m.graph_path.join(" → ")}
                                </span>
                                {m.self_rag_tokens?.is_sup && (
                                  <span className="bg-emerald-100 text-emerald-800 px-1.5 py-0.5 rounded font-bold">
                                    {m.self_rag_tokens.is_sup}
                                  </span>
                                )}
                              </div>
                            )}
                          </td>
                        </tr>
                      ))}
                      {(auditData?.msme_43bh_flags?.length || 0) === 0 && (
                        <tr><td colSpan={5} className="py-4 text-center text-slate-400">No MSME 43B(h) delays flagged.</td></tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>

              <div>
                <h3 className="text-xs font-bold text-purple-900 mb-2">Section 40(a)(ia) Missing TDS Deduction Risks</h3>
                <div className="overflow-x-auto border border-slate-200 rounded-xl">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-purple-50 text-purple-900 font-mono text-[11px]">
                      <tr>
                        <th className="py-2 px-3">Invoice No</th>
                        <th className="py-2 px-3">Vendor & Description</th>
                        <th className="py-2 px-3 text-right">Taxable Value</th>
                        <th className="py-2 px-3 text-right">Expected TDS</th>
                        <th className="py-2 px-3">Section & Disallowance</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {(auditData?.tds_risk_flags || []).map((t: any, idx: number) => (
                        <tr key={idx}>
                          <td className="py-2 px-3 font-mono font-bold">{t.invoice_number}</td>
                          <td className="py-2 px-3">
                            <div className="font-semibold">{t.supplier_name}</div>
                            <div className="text-[10px] text-slate-500">{t.description}</div>
                          </td>
                          <td className="py-2 px-3 text-right font-mono">₹{t.taxable_value?.toLocaleString("en-IN")}</td>
                          <td className="py-2 px-3 text-right font-mono text-purple-700 font-bold">₹{t.expected_tds?.toLocaleString("en-IN")}</td>
                          <td className="py-2 px-3 text-[11px] space-y-1">
                            <div><span className="font-bold text-[#1C1E5D]">{t.applicable_section}</span> — {t.note}</div>
                            {t.graph_path && t.graph_path.length > 0 && (
                              <div className="flex flex-wrap items-center gap-1.5 text-[10px] font-mono">
                                <span className="bg-purple-100 text-purple-900 px-1.5 py-0.5 rounded font-bold">
                                  Graph: {t.graph_path.join(" → ")}
                                </span>
                                {t.self_rag_tokens?.is_rel && (
                                  <span className="bg-blue-100 text-blue-800 px-1.5 py-0.5 rounded font-bold">
                                    {t.self_rag_tokens.is_rel}
                                  </span>
                                )}
                                {t.self_rag_tokens?.is_sup && (
                                  <span className="bg-emerald-100 text-emerald-800 px-1.5 py-0.5 rounded font-bold">
                                    {t.self_rag_tokens.is_sup}
                                  </span>
                                )}
                              </div>
                            )}
                          </td>
                        </tr>
                      ))}
                      {(auditData?.tds_risk_flags?.length || 0) === 0 && (
                        <tr><td colSpan={5} className="py-4 text-center text-slate-400">No missing TDS flags detected.</td></tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {/* TAB 5: FORM 26AS TDS CREDIT MATCHER */}
          {activeTab === "26as" && (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-slate-500 font-mono text-[11px] border-b border-slate-200">
                  <tr>
                    <th className="py-2.5 px-3">Deductor Name & TAN</th>
                    <th className="py-2.5 px-3">Section</th>
                    <th className="py-2.5 px-3 text-right">Books TDS</th>
                    <th className="py-2.5 px-3 text-right">Form 26AS TDS</th>
                    <th className="py-2.5 px-3 text-right">Shortfall</th>
                    <th className="py-2.5 px-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {(tds26asData?.records || []).map((r: any, idx: number) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="py-2.5 px-3">
                        <div className="font-semibold">{r.client_name}</div>
                        <div className="text-[10px] font-mono text-slate-400">{r.client_tan}</div>
                      </td>
                      <td className="py-2.5 px-3 font-mono">{r.section}</td>
                      <td className="py-2.5 px-3 text-right font-mono">₹{r.tds_deducted_books?.toLocaleString("en-IN")}</td>
                      <td className="py-2.5 px-3 text-right font-mono">₹{r.tds_in_26as?.toLocaleString("en-IN")}</td>
                      <td className="py-2.5 px-3 text-right font-mono font-bold text-red-600">₹{(r.variance || 0).toLocaleString("en-IN")}</td>
                      <td className="py-2.5 px-3">
                        <span className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold ${
                          r.status === "MATCHED" ? "bg-emerald-100 text-emerald-700" : "bg-red-100 text-red-700"
                        }`}>
                          {r.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
