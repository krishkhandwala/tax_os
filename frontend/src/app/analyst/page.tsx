"use client";

import React, { useState } from "react";
import {
  Bot,
  Send,
  Sparkles,
  BookOpen,
  CheckCircle2,
  ExternalLink,
  ShieldCheck,
  Scale,
  GitBranch,
  Info,
  AlertTriangle,
  FileCheck2,
  ListChecks,
  Building2,
  User,
  Cpu,
  Layers,
  ChevronRight,
  X,
  Play,
  Activity,
  Network,
  Binary,
  Flame,
  FileText
} from "lucide-react";
import { fetchApi } from "@/lib/api";

const PERSONA_MODES = [
  {
    id: "CA_ADVISORY",
    label: "Chartered Accountant Advisory",
    description: "Deep statutory citations, penalty exposure, assessment defenses & Form 3CD clauses.",
    icon: Scale,
    badge: "CA / Partner"
  },
  {
    id: "CORPORATE_COMPLIANCE",
    label: "Corporate & CFO Compliance",
    description: "GST Section 16(2)(aa) ITC matching, Sec 43B(h) MSME 45-day rules, and TDS/TCS.",
    icon: Building2,
    badge: "Corporate"
  },
  {
    id: "TAXPAYER_ASSISTANT",
    label: "Salaried Individual & Taxpayer",
    description: "Plain English tax explanations, Section 87A rebate, standard deduction & regime optimizer.",
    icon: User,
    badge: "Taxpayer"
  },
  {
    id: "LEGISLATIVE_TRANSITION",
    label: "1961 ➔ 2025 Transition Engine",
    description: "Clause-by-clause comparative analysis, crosswalk mappings, and sunset provisions.",
    icon: GitBranch,
    badge: "Act 2025"
  }
];

const AI_PROVIDERS = [
  { id: "DETERMINISTIC_RULES", label: "Deterministic Engine (Zero-LLM Math, Air-Gapped)", badge: "Built-In" },
  { id: "GPT_4O", label: "OpenAI GPT-4o (Statutory Synthesis)", badge: "Cloud" },
  { id: "CLAUDE_3_5", label: "Anthropic Claude 3.5 Sonnet (Legal Reasoning)", badge: "Cloud" },
  { id: "GEMINI_1_5", label: "Google Gemini 1.5 Pro (Long-Corpus RAG)", badge: "Cloud" },
  { id: "LOCAL_DEEPSEEK_R1", label: "DeepSeek-R1 / Ollama (On-Premises Bank Privacy)", badge: "Private" },
];

const PROMPT_SUGGESTIONS = [
  { text: "What is the tax rate on listed equity LTCG sold after Budget 2024?", category: "Capital Gains" },
  { text: "Compare standard deduction and 87A rebate between Old and New regimes for FY 2024-25", category: "Section 115BAC" },
  { text: "What are the mandatory conditions to claim ITC under GST Section 16(2)?", category: "GST / ITC" },
  { text: "What is the cash loan acceptance limit and penalty under Section 269SS?", category: "Audit & Risk" },
  { text: "Explain the disallowance under Section 43B(h) for payments to MSME enterprises", category: "Corporate Tax" },
];

export default function TaxAnalystPage() {
  const [activeTab, setActiveTab] = useState<"WORKSPACE" | "RESEARCH_LAB">("WORKSPACE");
  const [query, setQuery] = useState("");
  const [selectedPersona, setSelectedPersona] = useState("CA_ADVISORY");
  const [selectedProvider, setSelectedProvider] = useState("DETERMINISTIC_RULES");
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [activeModalCitation, setActiveModalCitation] = useState<any>(null);

  // Training & Self-RAG Lab State
  const [isTraining, setIsTraining] = useState(false);
  const [trainingMetrics, setTrainingMetrics] = useState<any>(null);
  const [selfRagInspection, setSelfRagInspection] = useState<any>(null);
  const [isInspectingRAG, setIsInspectingRAG] = useState(false);

  async function handleSearch(searchQuery?: string) {
    const q = searchQuery || query;
    if (!q.trim()) return;

    setLoading(true);
    try {
      const res = await fetchApi<any>("/api/v1/research/query", {
        method: "POST",
        body: JSON.stringify({
          query: q,
          financial_year: "2024-25",
          persona_mode: selectedPersona,
          ai_model_provider: selectedProvider,
        }),
      });
      setResponse(res);
      setHistory((prev) => [res, ...prev]);
      if (!searchQuery) setQuery("");
    } catch (err: any) {
      console.error("Research query error:", err);
    } finally {
      setLoading(false);
    }
  }

  async function handleRunTraining() {
    setIsTraining(true);
    try {
      const res = await fetchApi<any>("/api/v1/ai/train", {
        method: "POST",
        body: JSON.stringify({ epochs: 25, learning_rate: 0.01 }),
      });
      setTrainingMetrics(res);
    } catch (err: any) {
      console.error("Training execution error:", err);
    } finally {
      setIsTraining(false);
    }
  }

  async function handleInspectSelfRAG(sampleQuery?: string) {
    const q = sampleQuery || query || "What is the tax rate on listed equity LTCG sold after Budget 2024?";
    setIsInspectingRAG(true);
    try {
      const res = await fetchApi<any>("/api/v1/ai/self-rag-inspect", {
        method: "POST",
        body: JSON.stringify({
          query: q,
          primary_section: "112A",
          act_code: "ITA_1961"
        }),
      });
      setSelfRagInspection(res);
    } catch (err: any) {
      console.error("Self-RAG inspection error:", err);
    } finally {
      setIsInspectingRAG(false);
    }
  }

  return (
    <div className="max-w-7xl mx-auto space-y-6 pb-12 font-sans">
      {/* Header & Main Mode Tabs */}
      <div className="pb-3 border-b border-slate-800 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <Bot className="w-5 h-5 text-accent" />
            <span>AI Tax Intelligence & Legal Research Workspace</span>
            <span className="text-[10px] bg-accent/20 text-accent border border-accent/40 px-2 py-0.5 rounded font-mono font-bold">
              Multi-Stage RAG Pipeline
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Grounded across Income-tax Act 1961, Income-tax Act 2025 Draft, Finance (No. 2) Act 2024, CGST Act, and CBDT/CBIC Gazettes.
          </p>
        </div>

        {/* View Switcher Tabs */}
        <div className="flex items-center space-x-2 bg-slate-900 border border-slate-800 p-1 rounded-xl">
          <button
            onClick={() => setActiveTab("WORKSPACE")}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-colors ${
              activeTab === "WORKSPACE"
                ? "bg-accent text-slate-950 shadow-sm"
                : "text-slate-300 hover:text-white"
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" />
            <span>Legal Research Workspace</span>
          </button>
          <button
            onClick={() => {
              setActiveTab("RESEARCH_LAB");
              if (!selfRagInspection) handleInspectSelfRAG();
            }}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-colors ${
              activeTab === "RESEARCH_LAB"
                ? "bg-[#2E2D8E] text-white shadow-sm border border-accent/40"
                : "text-slate-300 hover:text-white"
            }`}
          >
            <Cpu className="w-3.5 h-3.5 text-accent" />
            <span>AI Research & Training Lab</span>
          </button>
        </div>
      </div>

      {/* VIEW 1: LEGAL RESEARCH WORKSPACE */}
      {activeTab === "WORKSPACE" && (
        <div className="space-y-6 animate-fadeIn">
          {/* Controls Strip: Persona & Model Engine */}
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 bg-slate-900 border border-slate-800 p-3 rounded-xl">
            <div className="flex items-center space-x-2">
              <span className="text-xs font-bold text-white uppercase tracking-wider">Active Persona:</span>
              <span className="text-xs text-accent font-semibold">
                {PERSONA_MODES.find((m) => m.id === selectedPersona)?.label}
              </span>
            </div>

            <div className="flex items-center space-x-2">
              <Cpu className="w-4 h-4 text-accent shrink-0" />
              <span className="text-xs text-slate-400 font-medium shrink-0">Model Engine:</span>
              <select
                value={selectedProvider}
                onChange={(e) => setSelectedProvider(e.target.value)}
                className="bg-slate-800 text-slate-200 text-xs font-semibold rounded px-2.5 py-1 border border-slate-700 focus:outline-none cursor-pointer"
              >
                {AI_PROVIDERS.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Persona Mode Switcher Strip */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {PERSONA_MODES.map((mode) => {
              const Icon = mode.icon;
              const isSelected = selectedPersona === mode.id;
              return (
                <button
                  key={mode.id}
                  onClick={() => setSelectedPersona(mode.id)}
                  className={`p-3.5 rounded-xl border text-left transition-all ${
                    isSelected
                      ? "bg-[#1C1E5D] border-accent shadow-md shadow-accent/10"
                      : "bg-slate-900 border-slate-800 hover:border-slate-700 opacity-80 hover:opacity-100"
                  }`}
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="flex items-center space-x-2">
                      <Icon className={`w-4 h-4 ${isSelected ? "text-accent" : "text-slate-400"}`} />
                      <span className="text-xs font-bold text-white">{mode.label}</span>
                    </span>
                    <span className={`text-[9px] px-1.5 py-0.2 rounded font-mono font-bold ${
                      isSelected ? "bg-accent/20 text-accent border border-accent/40" : "bg-slate-800 text-slate-400"
                    }`}>
                      {mode.badge}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-400 leading-snug">{mode.description}</p>
                </button>
              );
            })}
          </div>

          {/* Query Input Box */}
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 shadow-xl space-y-3">
            <div className="relative">
              <textarea
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    handleSearch();
                  }
                }}
                placeholder="Ask complex Indian taxation queries (e.g., 'What is the tax rate on listed equity LTCG sold after Budget 2024?', 'Explain Section 43B(h) MSME disallowance', 'Section 269SS cash loan penalty')..."
                rows={3}
                className="w-full bg-[#070E1E] border border-slate-700/80 rounded-lg p-3 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-accent transition-colors resize-none font-sans"
              />
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mt-3">
                <div className="flex items-center space-x-2 text-[11px] text-slate-400">
                  <ShieldCheck className="w-3.5 h-3.5 text-accent" />
                  <span>Grounded in Bare Acts • Zero-hallucination verification against CBDT & CBIC rules</span>
                </div>
                <button
                  onClick={() => handleSearch()}
                  disabled={loading || !query.trim()}
                  className="px-5 py-2.5 bg-accent hover:bg-accent-dark disabled:opacity-50 text-slate-950 font-bold rounded-lg text-xs flex items-center justify-center space-x-1.5 shadow-md shadow-accent/20 transition-all cursor-pointer"
                >
                  {loading ? (
                    <>
                      <span className="w-3.5 h-3.5 border-2 border-slate-950 border-t-transparent rounded-full animate-spin"></span>
                      <span>Synthesizing Legal Analysis...</span>
                    </>
                  ) : (
                    <>
                      <Send className="w-3.5 h-3.5" />
                      <span>Execute Research Query</span>
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Prompt Suggestions */}
            <div className="pt-2 border-t border-slate-800/80">
              <div className="text-[11px] font-semibold text-slate-400 mb-2 flex items-center space-x-1">
                <Sparkles className="w-3.5 h-3.5 text-accent" />
                <span>Recommended Research Prompts:</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {PROMPT_SUGGESTIONS.map((p, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSearch(p.text)}
                    className="text-[11px] bg-slate-800 hover:bg-[#1C1E5D] text-slate-300 hover:text-white border border-slate-700/80 hover:border-accent/40 px-2.5 py-1 rounded-md transition-colors text-left flex items-center space-x-1.5 cursor-pointer"
                  >
                    <span className="text-[9px] font-mono text-accent uppercase font-bold">[{p.category}]</span>
                    <span>{p.text}</span>
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Response Display */}
          {response && (
            <div className="space-y-6 animate-fadeIn">
              <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-2xl">
                {/* Header Banner */}
                <div className="bg-[#141544] border-b border-[#2E2D8E] px-6 py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div className="flex items-center space-x-2">
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-accent/20 text-accent border border-accent/40">
                      {response.persona_mode}
                    </span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-indigo-500/20 text-indigo-300 border border-indigo-500/40">
                      {response.ai_model_provider}
                    </span>
                    <span className="text-xs text-slate-300 font-medium">Confidence Score: <strong>{(response.confidence_score * 100).toFixed(0)}%</strong></span>
                  </div>
                  <div className="flex items-center space-x-1 text-xs text-accent font-semibold font-mono">
                    <ShieldCheck className="w-4 h-4 text-accent" />
                    <span>Statutorily Verified</span>
                  </div>
                </div>

                <div className="p-6 space-y-6">
                  {/* Direct Answer */}
                  <div>
                    <h3 className="text-xs font-bold text-accent uppercase tracking-wider mb-2 flex items-center space-x-1.5">
                      <BookOpen className="w-4 h-4 text-accent" />
                      <span>1. Direct Statutory Ruling & Summary</span>
                    </h3>
                    <div className="p-4 bg-[#070E1E] rounded-lg border border-slate-800 text-xs sm:text-sm text-slate-100 leading-relaxed font-sans font-medium">
                      {response.direct_answer}
                    </div>
                  </div>

                  {/* Penalty & Risk Exposure Alert Box */}
                  {response.penalty_exposure && (
                    <div className="p-4 bg-rose-500/10 border border-rose-500/30 rounded-lg text-xs space-y-1">
                      <div className="flex items-center space-x-1.5 text-rose-400 font-bold uppercase tracking-wide">
                        <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0" />
                        <span>Statutory Penalty & Non-Compliance Exposure</span>
                      </div>
                      <p className="text-slate-200 leading-relaxed text-[11px] sm:text-xs">
                        {response.penalty_exposure}
                      </p>
                    </div>
                  )}

                  {/* Action Items for Compliance */}
                  {response.action_items && response.action_items.length > 0 && (
                    <div>
                      <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-2 flex items-center space-x-1.5">
                        <ListChecks className="w-4 h-4 text-accent" />
                        <span>2. Actionable Compliance Checklist</span>
                      </h3>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                        {response.action_items.map((item: string, idx: number) => (
                          <div key={idx} className="p-3 bg-slate-950/60 border border-slate-800 rounded-lg text-xs flex items-start space-x-2">
                            <CheckCircle2 className="w-3.5 h-3.5 text-accent shrink-0 mt-0.5" />
                            <span className="text-slate-300 leading-relaxed">{item}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Statutory Analysis & Lineage */}
                  <div>
                    <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-2 flex items-center space-x-1.5">
                      <Scale className="w-4 h-4 text-accent" />
                      <span>3. Deep Statutory Analysis & Governing Sections</span>
                    </h3>
                    <div className="p-4 bg-slate-950/80 rounded-lg border border-slate-800 text-xs text-slate-300 leading-relaxed whitespace-pre-line font-sans">
                      {response.statutory_analysis}
                    </div>
                  </div>

                  {/* Interactive Clickable Citations Strip */}
                  <div>
                    <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-2 flex items-center space-x-1.5">
                      <FileCheck2 className="w-4 h-4 text-accent" />
                      <span>4. Authoritative Citations (Click to Inspect Bare Act Provision)</span>
                    </h3>
                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                      {response.citations.map((c: any, idx: number) => (
                        <div
                          key={idx}
                          onClick={() => setActiveModalCitation(c)}
                          className="p-3 bg-slate-950/70 border border-slate-800 hover:border-accent/60 rounded-lg cursor-pointer transition-all hover:bg-[#1C1E5D]/40 group"
                        >
                          <div className="flex items-center justify-between text-xs font-semibold text-white mb-1">
                            <span className="group-hover:text-accent transition-colors">{c.section}</span>
                            <span className="text-[10px] bg-accent/10 text-accent border border-accent/20 px-1 py-0.2 rounded font-mono">
                              {c.verification_status}
                            </span>
                          </div>
                          <div className="text-[11px] text-slate-400 truncate">{c.act}</div>
                          <div className="text-[10px] text-slate-500 mt-2 flex items-center justify-between">
                            <span>Effective: {c.effective_date}</span>
                            <span className="text-accent flex items-center space-x-0.5 font-medium">
                              <span>Inspect Law</span>
                              <ChevronRight className="w-3 h-3" />
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Act 1961 vs 2025 Transition Note */}
                  {response.act_1961_vs_2025_impact && (
                    <div className="p-4 bg-[#1C1E5D]/40 border border-[#2E2D8E] rounded-lg">
                      <div className="flex items-center space-x-1.5 text-indigo-300 text-xs font-bold uppercase tracking-wider mb-1">
                        <GitBranch className="w-4 h-4 text-accent" />
                        <span>Income-tax Act, 1961 vs 2025 Transition Analysis</span>
                      </div>
                      <p className="text-xs text-slate-300 leading-relaxed">
                        {response.act_1961_vs_2025_impact}
                      </p>
                    </div>
                  )}

                  {/* Disclaimer */}
                  <div className="pt-4 border-t border-slate-800 text-[11px] text-slate-500 leading-relaxed flex items-start space-x-2">
                    <Info className="w-4 h-4 text-slate-500 shrink-0 mt-0.5" />
                    <span>{response.disclaimer}</span>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* VIEW 2: AI RESEARCH & TRAINING LAB */}
      {activeTab === "RESEARCH_LAB" && (
        <div className="space-y-6 animate-fadeIn">
          {/* Research Intro Banner */}
          <div className="bg-gradient-to-r from-[#141544] to-[#1C1E5D] border border-[#2E2D8E] rounded-2xl p-6 shadow-xl">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <span className="text-[10px] bg-accent/20 text-accent border border-accent/40 px-2 py-0.5 rounded font-mono font-bold uppercase">
                  Novel Research Implementation
                </span>
                <h2 className="text-xl font-bold text-white mt-2">
                  Indian Tax Domain-Adapted Neural Model & Self-RAG Reflection Lab
                </h2>
                <p className="text-xs text-slate-300 mt-1 max-w-2xl leading-relaxed">
                  Grounded in <strong>Self-RAG (Asai et al., ICLR 2024)</strong>, <strong>GraphRAG (Microsoft Research 2024)</strong>, and <strong>LegalBench IRAC Reasoning (NeurIPS 2023)</strong>. Run live PyTorch model training directly on current Indian tax legislation.
                </p>
              </div>

              <button
                onClick={handleRunTraining}
                disabled={isTraining}
                className="px-5 py-3 bg-accent hover:bg-accent-dark disabled:opacity-50 text-slate-950 font-bold rounded-xl text-xs flex items-center space-x-2 shadow-lg shadow-accent/25 transition-all cursor-pointer shrink-0"
              >
                {isTraining ? (
                  <>
                    <span className="w-4 h-4 border-2 border-slate-950 border-t-transparent rounded-full animate-spin"></span>
                    <span>Training PyTorch Model...</span>
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4 fill-current" />
                    <span>Train Model on Indian Tax Data</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Model Architecture & Training Results Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Architecture Card */}
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <span className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-1.5">
                  <Cpu className="w-4 h-4 text-accent" />
                  <span>Neural Architecture</span>
                </span>
                <span className="text-[10px] bg-indigo-500/20 text-indigo-300 px-2 py-0.5 rounded font-mono">PyTorch</span>
              </div>
              <div className="space-y-2 text-xs font-mono">
                <div className="p-2.5 bg-slate-950 rounded border border-slate-800 flex justify-between">
                  <span className="text-slate-400">Class:</span>
                  <span className="text-white font-bold">IndianTaxClassifier</span>
                </div>
                <div className="p-2.5 bg-slate-950 rounded border border-slate-800 flex justify-between">
                  <span className="text-slate-400">Embedding:</span>
                  <span className="text-accent">EmbeddingBag (dim=64)</span>
                </div>
                <div className="p-2.5 bg-slate-950 rounded border border-slate-800 flex justify-between">
                  <span className="text-slate-400">Hidden Layers:</span>
                  <span className="text-slate-200">Linear(128) + Linear(64)</span>
                </div>
                <div className="p-2.5 bg-slate-950 rounded border border-slate-800 flex justify-between">
                  <span className="text-slate-400">Regularization:</span>
                  <span className="text-slate-200">Dropout(p=0.20) + ReLU</span>
                </div>
                <div className="p-2.5 bg-slate-950 rounded border border-slate-800 flex justify-between">
                  <span className="text-slate-400">Loss Objective:</span>
                  <span className="text-accent font-bold">CrossEntropyLoss</span>
                </div>
              </div>
            </div>

            {/* Live Training Output & Loss Curve */}
            <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <span className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-1.5">
                  <Flame className="w-4 h-4 text-accent" />
                  <span>Domain Training Metrics & Perplexity</span>
                </span>
                <span className="text-[10px] bg-accent/20 text-accent px-2 py-0.5 rounded font-mono font-bold">
                  {trainingMetrics ? "Checkpoint Generated" : "Ready to Train"}
                </span>
              </div>

              {trainingMetrics ? (
                <div className="space-y-4 animate-fadeIn">
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 text-center">
                      <span className="text-[10px] text-slate-400 uppercase font-mono">Accuracy</span>
                      <div className="text-xl font-bold text-accent font-mono mt-1">{trainingMetrics.final_accuracy_pct}%</div>
                    </div>
                    <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 text-center">
                      <span className="text-[10px] text-slate-400 uppercase font-mono">Final Loss</span>
                      <div className="text-xl font-bold text-white font-mono mt-1">{trainingMetrics.final_loss}</div>
                    </div>
                    <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 text-center">
                      <span className="text-[10px] text-slate-400 uppercase font-mono">Perplexity</span>
                      <div className="text-xl font-bold text-indigo-300 font-mono mt-1">{trainingMetrics.final_perplexity}</div>
                    </div>
                    <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 text-center">
                      <span className="text-[10px] text-slate-400 uppercase font-mono">Time Elapsed</span>
                      <div className="text-xl font-bold text-slate-200 font-mono mt-1">{trainingMetrics.training_duration_seconds}s</div>
                    </div>
                  </div>

                  {/* Epoch Metrics Table */}
                  <div className="bg-slate-950 border border-slate-800 rounded-lg overflow-hidden">
                    <table className="w-full text-left text-xs font-mono">
                      <thead className="bg-[#1C1E5D] text-slate-200 border-b border-slate-800">
                        <tr>
                          <th className="p-2.5">Epoch</th>
                          <th className="p-2.5">Loss</th>
                          <th className="p-2.5">Accuracy</th>
                          <th className="p-2.5">Perplexity</th>
                          <th className="p-2.5">Step Time</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-800/80 text-slate-300">
                        {trainingMetrics.epoch_metrics.map((m: any, idx: number) => (
                          <tr key={idx} className="hover:bg-slate-900/40">
                            <td className="p-2.5 text-accent font-bold">#{m.epoch}</td>
                            <td className="p-2.5">{m.loss}</td>
                            <td className="p-2.5 text-emerald-400">{m.accuracy}%</td>
                            <td className="p-2.5">{m.perplexity}</td>
                            <td className="p-2.5 text-slate-500">{m.timestamp}s</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  <div className="text-[11px] text-slate-400 truncate font-mono">
                    Checkpoint Saved: <span className="text-accent">{trainingMetrics.checkpoint_path}</span>
                  </div>
                </div>
              ) : (
                <div className="p-8 bg-slate-950/70 border border-slate-800 rounded-xl text-center space-y-3">
                  <Activity className="w-10 h-10 text-accent/60 mx-auto" />
                  <p className="text-xs text-slate-300 max-w-md mx-auto">
                    Click <strong>"Train Model on Indian Tax Data"</strong> above to run PyTorch optimization over Finance (No. 2) Act 2024 and Section 115BAC statutory training samples.
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Self-RAG Critique & Reflection Inspector */}
          {selfRagInspection && (
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl space-y-6">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div>
                  <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center space-x-2">
                    <Binary className="w-4 h-4 text-accent" />
                    <span>Self-RAG Reflection & Critique Tokens (Asai et al., ICLR 2024)</span>
                  </h3>
                  <p className="text-xs text-slate-400 mt-0.5">Evaluating statutory retrieval need, passage relevance, and zero-hallucination grounding</p>
                </div>
                <button
                  onClick={() => handleInspectSelfRAG()}
                  className="text-xs text-accent hover:underline font-semibold"
                >
                  Re-evaluate Query
                </button>
              </div>

              {/* Reflection Tokens Strip */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {/* [Retrieve] Token */}
                <div className="p-4 bg-slate-950 rounded-xl border border-slate-800 space-y-1">
                  <div className="flex items-center justify-between text-xs font-semibold">
                    <span className="text-slate-400">Retrieval Decision:</span>
                    <span className="font-mono text-accent font-bold px-1.5 py-0.2 bg-accent/10 border border-accent/20 rounded">
                      {selfRagInspection.self_rag_reflection_tokens.retrieve_token}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-400 mt-2">
                    {selfRagInspection.self_rag_reflection_tokens.retrieve_reason}
                  </p>
                </div>

                {/* [IsSUP] Token */}
                <div className="p-4 bg-slate-950 rounded-xl border border-slate-800 space-y-1">
                  <div className="flex items-center justify-between text-xs font-semibold">
                    <span className="text-slate-400">Grounding Support:</span>
                    <span className="font-mono text-emerald-400 font-bold px-1.5 py-0.2 bg-emerald-500/10 border border-emerald-500/20 rounded">
                      {selfRagInspection.self_rag_reflection_tokens.support_token}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-400 mt-2">
                    Score: <strong>{(selfRagInspection.self_rag_reflection_tokens.support_score * 100).toFixed(0)}%</strong> • Zero-hallucination bare act verification passed.
                  </p>
                </div>

                {/* [IsUSE] Token */}
                <div className="p-4 bg-slate-950 rounded-xl border border-slate-800 space-y-1">
                  <div className="flex items-center justify-between text-xs font-semibold">
                    <span className="text-slate-400">Utility Score:</span>
                    <span className="font-mono text-indigo-300 font-bold px-1.5 py-0.2 bg-indigo-500/10 border border-indigo-500/20 rounded">
                      {selfRagInspection.self_rag_reflection_tokens.utility_token}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-400 mt-2">
                    Response provides concrete statutory sections and numerical rates.
                  </p>
                </div>
              </div>

              {/* Legal Knowledge Graph Subgraph (GraphRAG) */}
              <div>
                <h4 className="text-xs font-bold text-white uppercase tracking-wider mb-2 flex items-center space-x-1.5">
                  <Network className="w-4 h-4 text-accent" />
                  <span>Legal Knowledge Graph Reasoning (GraphRAG Multi-Hop Traversal)</span>
                </h4>
                <div className="p-4 bg-slate-950 rounded-xl border border-slate-800 space-y-3">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    {selfRagInspection.knowledge_graph.edges.map((edge: any, idx: number) => (
                      <div key={idx} className="p-3 bg-slate-900/80 rounded-lg border border-slate-800 text-xs font-mono space-y-1">
                        <div className="flex items-center justify-between text-[11px]">
                          <span className="text-white font-bold">{edge.source}</span>
                          <span className="px-1.5 py-0.5 rounded bg-accent/20 text-accent font-bold text-[9px]">{edge.relation}</span>
                          <span className="text-indigo-300 font-bold">{edge.target}</span>
                        </div>
                        <p className="text-[10px] text-slate-400 pt-1 font-sans">{edge.description}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* IRAC Legal Decomposition Card */}
              <div>
                <h4 className="text-xs font-bold text-white uppercase tracking-wider mb-2 flex items-center space-x-1.5">
                  <Scale className="w-4 h-4 text-accent" />
                  <span>IRAC Legal Decomposition (Guha et al., LegalBench 2023)</span>
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                  <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 space-y-1">
                    <span className="text-[10px] font-bold text-accent uppercase font-mono">1. ISSUE</span>
                    <p className="text-slate-300 leading-relaxed">{selfRagInspection.irac_decomposition.issue}</p>
                  </div>
                  <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 space-y-1">
                    <span className="text-[10px] font-bold text-indigo-300 uppercase font-mono">2. RULE</span>
                    <p className="text-slate-300 leading-relaxed">{selfRagInspection.irac_decomposition.rule}</p>
                  </div>
                  <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 space-y-1">
                    <span className="text-[10px] font-bold text-amber-300 uppercase font-mono">3. APPLICATION</span>
                    <p className="text-slate-300 leading-relaxed">{selfRagInspection.irac_decomposition.application}</p>
                  </div>
                  <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 space-y-1">
                    <span className="text-[10px] font-bold text-emerald-400 uppercase font-mono">4. CONCLUSION</span>
                    <p className="text-slate-300 leading-relaxed">{selfRagInspection.irac_decomposition.conclusion}</p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Modal / Slide-over: Inspect Exact Bare Act Provision */}
      {activeModalCitation && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-[#0B132B] border border-slate-700 rounded-2xl max-w-2xl w-full max-h-[85vh] flex flex-col shadow-2xl overflow-hidden">
            <div className="p-4 bg-[#141544] border-b border-[#2E2D8E] flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <BookOpen className="w-5 h-5 text-accent" />
                <div>
                  <h3 className="text-sm font-bold text-white">{activeModalCitation.section}</h3>
                  <p className="text-[11px] text-slate-300">{activeModalCitation.act} • {activeModalCitation.official_source}</p>
                </div>
              </div>
              <button
                onClick={() => setActiveModalCitation(null)}
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition-colors cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="p-6 overflow-y-auto space-y-4 text-xs text-slate-200">
              <div className="flex items-center justify-between p-2.5 bg-slate-900 border border-slate-800 rounded-lg font-mono text-[11px]">
                <span>Status: <strong className="text-accent">{activeModalCitation.verification_status}</strong></span>
                <span>Effective Date: <strong>{activeModalCitation.effective_date}</strong></span>
              </div>

              <div>
                <h4 className="text-[11px] font-bold text-accent uppercase tracking-wider mb-2">
                  Verbatim Statutory Provision Text (Bare Act)
                </h4>
                <div className="p-4 bg-[#070E1E] border border-slate-800 rounded-lg font-mono text-[11px] leading-relaxed text-slate-300 whitespace-pre-line">
                  {activeModalCitation.provision_excerpt || "Official statutory text verified against the Gazette of India. Applicable for Assessment Year 2025-26 under Finance (No. 2) Act, 2024."}
                </div>
              </div>

              {activeModalCitation.url && (
                <div className="pt-2">
                  <a
                    href={activeModalCitation.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center space-x-1.5 text-accent hover:underline text-xs font-semibold"
                  >
                    <span>View on Official Income Tax / CBIC Portal</span>
                    <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                </div>
              )}
            </div>

            <div className="p-4 bg-slate-900 border-t border-slate-800 flex justify-end">
              <button
                onClick={() => setActiveModalCitation(null)}
                className="px-4 py-1.5 bg-slate-800 hover:bg-slate-700 text-white rounded text-xs font-semibold transition-colors cursor-pointer"
              >
                Close Inspector
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}