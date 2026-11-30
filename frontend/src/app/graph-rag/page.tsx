"use client";

import React, { useState, useEffect } from "react";
import {
  GitMerge,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  Sparkles,
  Layers,
  Scale,
  Calculator,
  Search,
  BookOpen,
  HelpCircle,
  Network
} from "lucide-react";

export default function GraphRAGSelfRAGPage() {
  const [query, setQuery] = useState("We delayed payment of 15 lakh to an MSME enterprise by 60 days u/s 43B(h)");
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [graphData, setGraphData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [activeTab, setActiveTab] = useState<string>("reasoning");

  const sampleScenarios = [
    {
      title: "MSME 45-Day Payment Delay (S.43B(h))",
      text: "We delayed payment of 15 lakh to an MSME enterprise by 60 days u/s 43B(h)"
    },
    {
      title: "Foreign SaaS Software Payments (S.195)",
      text: "Software license payment of 145000 to Microsoft Ireland without TDS under Section 195"
    },
    {
      title: "Standard Deduction & Slabs (S.115BAC)",
      text: "Standard deduction on salary under Section 115BAC for Assessment Year 2025-26"
    },
    {
      title: "Employee PF/ESI Late Deposit (S.36(1)(va))",
      text: "Employee PF contribution deposited 5 days after the 15th due date under Section 36(1)(va)"
    },
    {
      title: "GST Invoice Missing in GSTR-2B (S.16(2)(aa))",
      text: "Vendor collected 54000 GST but invoice is missing in GSTR-2B under Section 16(2)(aa)"
    }
  ];

  const runAnalysis = async (queryText?: string) => {
    const q = queryText || query;
    setLoading(true);
    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/graph-rag/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q, financial_year: "2024-25" })
      });
      const data = await res.json();
      setAnalysisResult(data);
    } catch (e) {
      console.error("Failed to run GraphRAG analysis", e);
    } finally {
      setLoading(false);
    }
  };

  const fetchGraphNodes = async () => {
    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/graph-rag/graph-nodes");
      const data = await res.json();
      setGraphData(data);
    } catch (e) {
      console.error("Failed to fetch graph data", e);
    }
  };

  useEffect(() => {
    runAnalysis();
    fetchGraphNodes();
  }, []);

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-[#141544] via-[#1C1E5D] to-[#2E2D8E] rounded-2xl p-6 text-white border border-[#3E3CBA] shadow-lg flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <span className="bg-accent/20 text-accent border border-accent/40 text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase">
              Next-Gen Architecture
            </span>
            <span className="text-xs text-slate-300 font-mono">Temporal Knowledge Graph + Self-RAG (ICLR 2024)</span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight mt-1">Graph-Augmented Self-RAG Intelligence</h1>
          <p className="text-xs text-slate-300 max-w-2xl mt-1">
            Traverses multi-hop statutory subgraphs across Acts, Sections, and Supreme Court rulings.
            Self-RAG critique tokens eradicate hallucinations, while exact rupee figures are verified by deterministic execution.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 text-xs px-3 py-1.5 rounded-xl font-mono flex items-center gap-1.5 font-bold">
            <ShieldCheck className="w-4 h-4" /> 0% Hallucination Math
          </span>
        </div>
      </div>

      {/* Query Bar & Pre-loaded Scenarios */}
      <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm space-y-3">
        <label className="text-xs font-bold text-slate-600 block">Enter Tax & Statutory Query</label>
        <div className="flex gap-2">
          <div className="relative flex-1">
            <Search className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="w-full pl-9 pr-4 py-2 text-xs border border-slate-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-[#1C1E5D]"
              placeholder="e.g. We delayed payment to an MSME enterprise by 50 days..."
            />
          </div>
          <button
            onClick={() => runAnalysis()}
            disabled={loading}
            className="bg-[#1C1E5D] hover:bg-[#2E2D8E] text-white px-5 py-2 rounded-xl text-xs font-bold transition shadow-sm flex items-center gap-1.5 disabled:opacity-50"
          >
            {loading ? <Sparkles className="w-4 h-4 animate-spin" /> : <GitMerge className="w-4 h-4" />}
            {loading ? "Traversing..." : "Trace Reasoning Path"}
          </button>
        </div>

        {/* Quick Scenario Chips */}
        <div className="pt-2 flex flex-wrap gap-2 items-center">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Try Scenarios:</span>
          {sampleScenarios.map((s, idx) => (
            <button
              key={idx}
              onClick={() => {
                setQuery(s.text);
                runAnalysis(s.text);
              }}
              className="text-[11px] bg-slate-50 hover:bg-slate-100 border border-slate-200 text-slate-700 px-2.5 py-1 rounded-lg transition"
            >
              {s.title}
            </button>
          ))}
        </div>
      </div>

      {/* Self-RAG Reflection Token Center */}
      {analysisResult?.reflection_tokens && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
            <div className="text-[10px] font-mono text-slate-400 font-bold uppercase">Token 1: Retrieval Gating</div>
            <div className="text-base font-bold text-[#1C1E5D] font-mono mt-1">
              {analysisResult.reflection_tokens.retrieve}
            </div>
            <p className="text-[11px] text-slate-500 mt-1">Routes queries to graph search or deterministic math.</p>
          </div>

          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
            <div className="text-[10px] font-mono text-slate-400 font-bold uppercase">Token 2: Passage Relevance</div>
            <div className="text-base font-bold text-blue-600 font-mono mt-1">
              {analysisResult.reflection_tokens.is_rel}
            </div>
            <p className="text-[11px] text-slate-500 mt-1">Scores textual overlap with statutory Bare Act provisions.</p>
          </div>

          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
            <div className="text-[10px] font-mono text-slate-400 font-bold uppercase">Token 3: Faithfulness Grounding</div>
            <div className="text-base font-bold text-emerald-600 font-mono mt-1">
              {analysisResult.reflection_tokens.is_sup}
            </div>
            <p className="text-[11px] text-slate-500 mt-1">Verifies every section and rupee amount cited.</p>
          </div>

          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
            <div className="text-[10px] font-mono text-slate-400 font-bold uppercase">Token 4: Utility Rating</div>
            <div className="text-base font-bold text-purple-600 font-mono mt-1">
              {analysisResult.reflection_tokens.is_use}
            </div>
            <p className="text-[11px] text-slate-500 mt-1">Actionable compliance advice without ambiguity.</p>
          </div>
        </div>
      )}

      {/* Multi-Hop Reasoning Path Visualization */}
      {analysisResult?.reasoning_path && analysisResult.reasoning_path.length > 0 && (
        <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Network className="w-4 h-4 text-accent" />
              <h2 className="text-sm font-bold text-[#1C1E5D]">Multi-Hop Statutory Reasoning Path</h2>
            </div>
            <span className="text-xs bg-purple-50 text-purple-700 font-mono px-2.5 py-0.5 rounded-full font-bold">
              {analysisResult.reasoning_path.length} Statutory Hops
            </span>
          </div>

          {/* Path Flow */}
          <div className="flex flex-col md:flex-row items-center gap-3 overflow-x-auto p-3 bg-slate-50 rounded-xl border border-slate-100">
            {analysisResult.reasoning_path.map((nodeTitle: string, index: number) => (
              <React.Fragment key={index}>
                <div className="bg-white p-3 rounded-lg border border-slate-200 shadow-sm text-xs max-w-xs shrink-0">
                  <div className="text-[10px] font-mono text-slate-400 font-bold">Hop {index + 1}</div>
                  <div className="font-bold text-[#1C1E5D] mt-0.5 line-clamp-2">{nodeTitle}</div>
                </div>
                {index < analysisResult.reasoning_path.length - 1 && (
                  <ArrowRight className="w-5 h-5 text-accent shrink-0 hidden md:block" />
                )}
              </React.Fragment>
            ))}
          </div>

          {/* Precedence Banner */}
          <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg flex items-center gap-2 text-xs text-blue-800">
            <Scale className="w-4 h-4 text-blue-700 shrink-0" />
            <span>{analysisResult.precedence_note}</span>
          </div>
        </div>
      )}

      {/* Deterministic Execution Handoff Box (When numerical action triggered) */}
      {analysisResult?.deterministic_execution && (
        <div className="bg-emerald-50 rounded-xl p-5 border border-emerald-200 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Calculator className="w-4 h-4 text-emerald-700" />
              <h3 className="text-sm font-bold text-emerald-900">Deterministic Mathematical Handoff</h3>
            </div>
            <span className="text-xs bg-emerald-100 text-emerald-800 font-mono px-2.5 py-0.5 rounded-full font-bold">
              100% Deterministic Python Proof
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div className="bg-white p-3 rounded-lg border border-emerald-100">
              <span className="text-slate-400 block text-[10px]">Action Triggered</span>
              <span className="font-bold text-slate-800">{analysisResult.deterministic_execution.action}</span>
            </div>
            <div className="bg-white p-3 rounded-lg border border-emerald-100">
              <span className="text-slate-400 block text-[10px]">Disallowed Expenditure</span>
              <span className="font-mono font-bold text-red-600 text-sm">
                ₹{analysisResult.deterministic_execution.disallowed_expenditure?.toLocaleString("en-IN")}
              </span>
            </div>
            <div className="bg-white p-3 rounded-lg border border-emerald-100">
              <span className="text-slate-400 block text-[10px]">Estimated Tax Add-Back Penalty (25%)</span>
              <span className="font-mono font-bold text-emerald-700 text-sm">
                ₹{analysisResult.deterministic_execution.estimated_corporate_tax_add_back?.toLocaleString("en-IN")}
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Legal Opinion Output */}
      {analysisResult?.legal_opinion && (
        <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm space-y-3">
          <div className="flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-[#1C1E5D]" />
            <h3 className="text-sm font-bold text-[#1C1E5D]">Synthesized Statutory Opinion</h3>
          </div>
          <div className="text-xs text-slate-700 leading-relaxed whitespace-pre-line bg-slate-50 p-4 rounded-xl border border-slate-100 font-mono">
            {analysisResult.legal_opinion}
          </div>
        </div>
      )}

      {/* Full Knowledge Graph Node Explorer */}
      {graphData?.nodes && (
        <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Layers className="w-4 h-4 text-slate-600" />
              <h3 className="text-sm font-bold text-[#1C1E5D]">Active Knowledge Graph Corpus ({graphData.node_count} Nodes, {graphData.edge_count} Edges)</h3>
            </div>
            <span className="text-xs font-mono text-slate-500">AY 2025-26 Active Nodes</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-h-80 overflow-y-auto">
            {graphData.nodes.map((node: any) => (
              <div key={node.id} className="p-3 bg-slate-50 rounded-lg border border-slate-100 text-xs space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-[#1C1E5D]">{node.title}</span>
                  <span className="text-[9px] bg-slate-200 px-1.5 py-0.5 rounded font-mono font-bold">
                    {node.type}
                  </span>
                </div>
                <p className="text-[11px] text-slate-500">{node.description || node.authority}</p>
                <div className="flex items-center justify-between text-[10px] text-slate-400 pt-1">
                  <span>Authority: {node.authority}</span>
                  <span>Precedence Rank: {node.precedence_rank}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
