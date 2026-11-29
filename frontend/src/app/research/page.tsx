"use client";

import React, { useState, useEffect } from "react";
import {
  Scale,
  Search,
  BookOpen,
  Filter,
  ExternalLink,
  GitBranch,
  ShieldCheck,
  CheckCircle2
} from "lucide-react";
import { fetchApi } from "@/lib/api";

export default function TaxLawResearchPage() {
  const [provisions, setProvisions] = useState<any[]>([]);
  const [mappings, setMappings] = useState<any[]>([]);
  const [selectedAct, setSelectedAct] = useState<string>("ALL");
  const [searchSection, setSearchSection] = useState("");
  const [selectedProvision, setSelectedProvision] = useState<any>(null);
  const [activeTab, setActiveTab] = useState<"PROVISIONS" | "MAPPINGS">("PROVISIONS");

  async function loadData() {
    try {
      const [provData, mapData] = await Promise.all([
        fetchApi<any[]>("/api/v1/research/provisions"),
        fetchApi<any[]>("/api/v1/research/section-mappings"),
      ]);
      setProvisions(provData);
      setMappings(mapData);
      if (provData.length > 0) setSelectedProvision(provData[0]);
    } catch (err) {
      console.error("Legal research load error:", err);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  const filteredProvisions = provisions.filter((p) => {
    if (selectedAct !== "ALL" && p.act_code !== selectedAct) return false;
    if (searchSection) {
      const q = searchSection.toLowerCase();
      return (
        p.section_number.toLowerCase().includes(q) ||
        p.title.toLowerCase().includes(q) ||
        p.provision_text.toLowerCase().includes(q)
      );
    }
    return true;
  });

  return (
    <div className="max-w-7xl mx-auto space-y-6 pb-12">
      {/* Header */}
      <div className="pb-3 border-b border-slate-800 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <Scale className="w-5 h-5 text-emerald-400" />
            <span>Tax Law Research & Bare Act Workspace</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Section-level bare acts for Income-tax Act, 1961, CGST Act, 2017, and Income-tax Act, 2025 crosswalk.
          </p>
        </div>

        {/* Tab Switcher */}
        <div className="flex items-center space-x-1 bg-slate-900 p-1 rounded-lg border border-slate-800 text-xs">
          <button
            onClick={() => setActiveTab("PROVISIONS")}
            className={`px-3 py-1 rounded font-medium transition-colors ${
              activeTab === "PROVISIONS" ? "bg-emerald-600 text-white font-semibold" : "text-slate-400 hover:text-slate-200"
            }`}
          >
            Bare Act Provisions
          </button>
          <button
            onClick={() => setActiveTab("MAPPINGS")}
            className={`px-3 py-1 rounded font-medium transition-colors flex items-center space-x-1 ${
              activeTab === "MAPPINGS" ? "bg-emerald-600 text-white font-semibold" : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <GitBranch className="w-3.5 h-3.5" />
            <span>1961 vs 2025 Mapping</span>
          </button>
        </div>
      </div>

      {activeTab === "PROVISIONS" ? (
        <>
          {/* Filter Bar */}
          <div className="flex flex-col sm:flex-row items-center justify-between gap-3 bg-slate-900 border border-slate-800 p-3 rounded-lg text-xs">
            <div className="relative w-full sm:w-80">
              <Search className="w-3.5 h-3.5 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchSection}
                onChange={(e) => setSearchSection(e.target.value)}
                placeholder="Search section (e.g. 115BAC, 112A, 269SS)..."
                className="w-full bg-slate-950 border border-slate-800 rounded pl-8 pr-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-emerald-500"
              />
            </div>

            <div className="flex items-center space-x-1.5">
              <span className="text-slate-400 text-[11px] mr-1">Act:</span>
              {["ALL", "ITA_1961", "CGST_2017"].map((act) => (
                <button
                  key={act}
                  onClick={() => setSelectedAct(act)}
                  className={`px-2.5 py-1 rounded text-[11px] font-medium transition-colors ${
                    selectedAct === act
                      ? "bg-slate-800 text-emerald-400 font-semibold border border-slate-700"
                      : "bg-slate-950 text-slate-400 hover:bg-slate-800"
                  }`}
                >
                  {act}
                </button>
              ))}
            </div>
          </div>

          {/* Split Section Browser */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Provisions List (5 Cols) */}
            <div className="lg:col-span-5 space-y-2.5 max-h-[600px] overflow-y-auto pr-1">
              {filteredProvisions.map((p) => (
                <div
                  key={p.id}
                  onClick={() => setSelectedProvision(p)}
                  className={`p-3.5 rounded-lg border text-xs cursor-pointer transition-colors ${
                    selectedProvision?.id === p.id
                      ? "bg-slate-850 border-emerald-500/60 shadow-sm"
                      : "bg-slate-900 border-slate-800 hover:bg-slate-850/60"
                  }`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-bold text-emerald-400 font-mono text-xs">
                      Section {p.section_number}{p.subsection_number ? `(${p.subsection_number})` : ""}
                    </span>
                    <span className="text-[10px] bg-slate-800 border border-slate-700 text-slate-300 px-1.5 py-0.5 rounded font-mono">
                      {p.act_code}
                    </span>
                  </div>
                  <h4 className="font-semibold text-slate-200 text-xs mb-1 line-clamp-1">{p.title}</h4>
                  <p className="text-[11px] text-slate-400 line-clamp-2 leading-relaxed">{p.summary}</p>
                </div>
              ))}
            </div>

            {/* Bare Act Reader (7 Cols) */}
            <div className="lg:col-span-7 bg-slate-900 border border-slate-800 rounded-lg p-5">
              {selectedProvision ? (
                <div className="space-y-5">
                  <div className="border-b border-slate-800 pb-3">
                    <div className="flex items-center space-x-2 font-mono text-xs text-slate-400 mb-1">
                      <span className="text-emerald-400 font-bold">Section {selectedProvision.section_number}</span>
                      <span>•</span>
                      <span>{selectedProvision.act_code}</span>
                      <span>•</span>
                      <span>Effective: {selectedProvision.effective_from}</span>
                    </div>
                    <h3 className="text-base font-bold text-white tracking-tight">{selectedProvision.title}</h3>
                  </div>

                  {/* Summary */}
                  <div className="p-3 bg-slate-950/60 rounded border border-slate-800 space-y-1">
                    <span className="text-[10px] uppercase font-semibold text-slate-400 tracking-wider block">
                      Executive Summary & Practical Applicability
                    </span>
                    <p className="text-xs text-slate-200 leading-relaxed font-sans">
                      {selectedProvision.summary}
                    </p>
                  </div>

                  {/* Bare Act Text */}
                  <div className="space-y-2">
                    <span className="text-[10px] uppercase font-semibold text-slate-400 tracking-wider block">
                      Statutory Bare Act Text
                    </span>
                    <div className="bg-slate-950/40 p-4 rounded-lg border border-slate-800 text-xs text-slate-300 font-mono leading-relaxed whitespace-pre-line">
                      {selectedProvision.provision_text}
                    </div>
                  </div>

                  {/* Provenance */}
                  <div className="flex items-center justify-between text-xs text-slate-400 pt-2 border-t border-slate-800 font-mono text-[11px]">
                    <span className="flex items-center space-x-1.5 text-emerald-400">
                      <ShieldCheck className="w-3.5 h-3.5" />
                      <span>{selectedProvision.verification_status}</span>
                    </span>
                    {selectedProvision.source_url && (
                      <a
                        href={selectedProvision.source_url}
                        target="_blank"
                        rel="noreferrer"
                        className="text-slate-400 hover:text-emerald-400 flex items-center space-x-1"
                      >
                        <span>Official Gazette</span>
                        <ExternalLink className="w-3 h-3" />
                      </a>
                    )}
                  </div>
                </div>
              ) : (
                <div className="p-12 text-center text-slate-500 text-xs">
                  Select a legal provision on the left to inspect statutory text.
                </div>
              )}
            </div>
          </div>
        </>
      ) : (
        /* Section Mapping Table (1961 vs 2025) */
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-5 space-y-4">
          <div className="border-b border-slate-800 pb-3">
            <h3 className="text-sm font-semibold text-white flex items-center space-x-2">
              <GitBranch className="w-4 h-4 text-emerald-400" />
              <span>Income-tax Act, 1961 to Income-tax Act, 2025 Crosswalk Matrix</span>
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Authoritative section-to-clause cross-reference ensuring seamless transition without legal version confusion.
            </p>
          </div>

          <div className="overflow-x-auto border border-slate-800 rounded-md">
            <table className="w-full text-xs">
              <thead>
                <tr className="bg-slate-950 text-slate-400 border-b border-slate-800 text-left text-[11px]">
                  <th className="p-3 font-semibold">Legacy Section (ITA 1961)</th>
                  <th className="p-3 font-semibold">New Clause (ITA 2025)</th>
                  <th className="p-3 font-semibold">Subject Matter</th>
                  <th className="p-3 font-semibold">Transitional Notes & Statutory Impact</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono">
                {mappings.map((m, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/40">
                    <td className="p-3 font-bold text-emerald-400">Section {m.legacy_section}</td>
                    <td className="p-3 font-bold text-blue-400">{m.new_section}</td>
                    <td className="p-3 font-sans text-slate-200 font-semibold">{m.subject}</td>
                    <td className="p-3 font-sans text-[11px] text-slate-300 max-w-md">
                      <div>{m.notes}</div>
                      <div className="text-[10px] text-slate-500 mt-1 font-mono">{m.transitional_rules}</div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
