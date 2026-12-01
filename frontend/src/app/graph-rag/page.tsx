"use client";

import React, { useState, useEffect } from "react";
import {
  GitMerge,
  ShieldCheck,
  ArrowRight,
  Sparkles,
  Scale,
  Search,
  BookOpen,
  Network,
  Cpu,
  Database,
  CheckCircle2
} from "lucide-react";

export default function GraphRAGSelfRAGPage() {
  const [query, setQuery] = useState("A real estate developer built a shopping mall for leasing. Can it claim GST construction ITC despite Section 17(5)?");
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [diagnostics, setDiagnostics] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [useNeuralModel, setUseNeuralModel] = useState<boolean>(false);
  const [loadingWeights, setLoadingWeights] = useState<boolean>(false);

  const sampleScenarios = [
    {
      title: "Shopping Mall GST ITC (Safari Retreats SC 2024)",
      text: "A real estate developer built a shopping mall for leasing. Can it claim GST construction ITC despite Section 17(5)?"
    },
    {
      title: "MSME 45-Day Payment Delay (S.43B(h))",
      text: "We delayed payment of Rs 15 Lakh to an MSME manufacturer by 60 days beyond agreement. Is it allowed if paid before ITR filing?"
    },
    {
      title: "Foreign SaaS Software (Engineering Analysis SC)",
      text: "We paid Rs 1,45,000 to Microsoft Ireland for Azure SaaS licenses. Must we deduct royalty TDS under Section 195?"
    },
    {
      title: "Employee PF Late Deposit (Checkmate SC)",
      text: "Employee PF contribution deposited 4 days after the 15th due date. Does Section 43B protect us?"
    },
    {
      title: "Out-of-Scope Abstention Test",
      text: "What is the Norwegian offshore maritime oil tax rate in 2030?"
    }
  ];

  const fetchDiagnostics = async () => {
    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/graph-rag/diagnostics");
      setDiagnostics(await res.json());
    } catch (e) {
      console.error(e);
    }
  };

  const runAnalysis = async (queryText?: string, forceNeural?: boolean) => {
    const q = queryText || query;
    const neuralFlag = forceNeural !== undefined ? forceNeural : useNeuralModel;
    setLoading(true);
    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/graph-rag/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q, financial_year: "2024-25", use_neural_model: neuralFlag })
      });
      const data = await res.json();
      setAnalysisResult(data);
    } catch (e) {
      console.error("Failed to run GraphRAG analysis", e);
    } finally {
      setLoading(false);
    }
  };

  const handleLoadNeuralWeights = async () => {
    setLoadingWeights(true);
    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/model-pipeline/model/load-neural", { method: "POST" });
      const data = await res.json();
      if (data.loaded) {
        setUseNeuralModel(true);
      }
      await fetchDiagnostics();
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingWeights(false);
    }
  };

  useEffect(() => {
    fetchDiagnostics();
    runAnalysis();
  }, []);

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-[#141544] via-[#1C1E5D] to-[#2E2D8E] rounded-2xl p-6 text-white border border-[#3E3CBA] shadow-lg flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="bg-accent/20 text-accent border border-accent/40 text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase">
              Zero Predefined Rules • Pure Neural + Graph
            </span>
            <span className="text-xs text-slate-300 font-mono">KùzuDB OpenCypher + HippoRAG PPR + Qwen2.5 DoRA</span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight mt-1">Graph-Augmented Self-RAG Intelligence</h1>
          <p className="text-xs text-slate-300 max-w-2xl mt-1">
            All statutory reasoning comes dynamically from Personalized PageRank subgraph traversal on KùzuDB + your trained Qwen2.5 PEFT neural weights.
            Zero hardcoded statutory if/elif rules.
          </p>
        </div>
        <div className="flex flex-col items-end gap-2">
          <button
            onClick={handleLoadNeuralWeights}
            disabled={loadingWeights || diagnostics?.neural_runtime?.neural_weights_in_memory}
            className="bg-accent hover:bg-emerald-600 disabled:bg-emerald-700/60 text-white px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-1.5 shadow-md"
          >
            {diagnostics?.neural_runtime?.neural_weights_in_memory ? (
              <><CheckCircle2 className="w-4 h-4" /> Qwen2.5+PEFT Loaded in RAM</>
            ) : loadingWeights ? (
              <><Cpu className="w-4 h-4 animate-spin" /> Loading Neural Weights...</>
            ) : (
              <><Cpu className="w-4 h-4" /> Load Live Qwen2.5+PEFT Weights</>
            )}
          </button>
          <span className="text-[10px] font-mono text-slate-300">
            Adapter on Disk: {diagnostics?.neural_runtime?.adapter_loaded ? "Active (73.9 MB)" : "Not Found"}
          </span>
        </div>
      </div>

      {/* Query Bar */}
      <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm space-y-3">
        <div className="flex items-center justify-between">
          <label className="text-xs font-bold text-slate-600">Enter Indian Tax & Statutory Query</label>
          <label className="flex items-center gap-2 text-xs font-medium text-slate-600 cursor-pointer">
            <input
              type="checkbox"
              checked={useNeuralModel}
              onChange={(e) => setUseNeuralModel(e.target.checked)}
              className="rounded border-slate-300"
            />
            Run Live Autoregressive Qwen2.5+PEFT Generation
          </label>
        </div>

        <div className="flex gap-2">
          <div className="relative flex-1">
            <Search className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && runAnalysis()}
              className="w-full pl-9 pr-4 py-2 text-xs border border-slate-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-[#1C1E5D]"
              placeholder="Ask any multi-hop Indian tax, GST, TDS, or Supreme Court precedent question..."
            />
          </div>
          <button
            onClick={() => runAnalysis()}
            disabled={loading}
            className="bg-[#1C1E5D] hover:bg-[#2E2D8E] text-white px-5 py-2 rounded-xl text-xs font-bold transition shadow-sm flex items-center gap-1.5 disabled:opacity-50"
          >
            {loading ? <Sparkles className="w-4 h-4 animate-spin" /> : <GitMerge className="w-4 h-4" />}
            {loading ? "Reasoning..." : "Analyze via Graph+AI"}
          </button>
        </div>

        <div className="pt-1 flex flex-wrap gap-2 items-center">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Test Queries:</span>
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

      {/* Self-RAG Reflection Tokens */}
      {analysisResult?.reflection_tokens && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
            <div className="text-[10px] font-mono text-slate-400 font-bold uppercase">Token 1: Retrieval Gate</div>
            <div className="text-base font-bold text-[#1C1E5D] font-mono mt-1">{analysisResult.reflection_tokens.retrieve}</div>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
            <div className="text-[10px] font-mono text-slate-400 font-bold uppercase">Token 2: Passage Relevance</div>
            <div className="text-base font-bold text-blue-600 font-mono mt-1">{analysisResult.reflection_tokens.is_rel}</div>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
            <div className="text-[10px] font-mono text-slate-400 font-bold uppercase">Token 3: Grounded Support</div>
            <div className={`text-base font-bold font-mono mt-1 ${
              analysisResult.reflection_tokens.is_sup.includes("INSUFFICIENT") ? "text-amber-600" : "text-emerald-600"
            }`}>
              {analysisResult.reflection_tokens.is_sup}
            </div>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
            <div className="text-[10px] font-mono text-slate-400 font-bold uppercase">Token 4: Utility Rating</div>
            <div className="text-base font-bold text-purple-600 font-mono mt-1">{analysisResult.reflection_tokens.is_use}</div>
          </div>
        </div>
      )}

      {/* Multi-Hop HippoRAG Path + Precedence */}
      {analysisResult?.reasoning_path && analysisResult.reasoning_path.length > 0 && (
        <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Network className="w-4 h-4 text-accent" />
              <h2 className="text-sm font-bold text-[#1C1E5D]">HippoRAG Personalized PageRank Multi-Hop Path</h2>
            </div>
            <span className="text-[11px] font-mono text-slate-500">
              {analysisResult.cypher_trace?.engine}: {analysisResult.cypher_trace?.matched_multihop_records ?? 0} Cypher hops verified
            </span>
          </div>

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

          <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg flex items-center gap-2 text-xs text-blue-800">
            <Scale className="w-4 h-4 text-blue-700 shrink-0" />
            <span>{analysisResult.precedence_note}</span>
          </div>
        </div>
      )}

      {/* Pure Neural / Graph Legal Opinion */}
      {analysisResult?.legal_opinion && (
        <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm space-y-3">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <BookOpen className="w-4 h-4 text-[#1C1E5D]" />
              <h3 className="text-sm font-bold text-[#1C1E5D]">Synthesized Statutory Reasoning</h3>
            </div>
            <span className="text-[10px] font-mono bg-slate-100 text-slate-700 px-2.5 py-1 rounded-full">
              Engine: {analysisResult.inference_engine}
            </span>
          </div>
          <div className="text-xs text-slate-700 leading-relaxed whitespace-pre-line bg-slate-50 p-4 rounded-xl border border-slate-100 font-mono">
            {analysisResult.legal_opinion}
          </div>
        </div>
      )}

      {/* Ranked PPR Nodes Table */}
      {analysisResult?.ranked_ppr_nodes && analysisResult.ranked_ppr_nodes.length > 0 && (
        <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm space-y-3">
          <div className="flex items-center gap-2">
            <Database className="w-4 h-4 text-purple-700" />
            <h3 className="text-sm font-bold text-[#1C1E5D]">Activated KùzuDB / HippoRAG Subgraph Nodes</h3>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {analysisResult.ranked_ppr_nodes.map((n: any) => (
              <div key={n.node_id} className="p-3 bg-slate-50 rounded-lg border border-slate-100 text-xs space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-[#1C1E5D]">{n.title}</span>
                  <span className="text-[10px] font-mono bg-purple-100 text-purple-800 px-1.5 py-0.5 rounded font-bold">
                    PPR: {n.ppr_score}
                  </span>
                </div>
                <p className="text-[11px] text-slate-600">{n.description}</p>
                <div className="flex justify-between text-[10px] text-slate-400 font-mono pt-1">
                  <span>{n.authority} • Rank {n.precedence_rank}</span>
                  <span>Effective {n.effective_from}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
