"use client";

import React, { useState, useEffect } from "react";
import AppShell from "@/components/AppShell";
import {
  Sparkles,
  GitBranch,
  Activity,
  ShieldCheck,
  AlertTriangle,
  RefreshCw,
  Clock,
  Layers,
  ArrowRight,
  TrendingDown,
  TrendingUp,
  Cpu,
  CheckCircle2,
  FileText
} from "lucide-react";

export default function DigitalTwinPage() {
  const [twinData, setTwinData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [recalculating, setRecalculating] = useState(false);
  const [expenseVal, setExpenseVal] = useState(6500000);
  const [recalcResult, setRecalcResult] = useState<any>(null);
  const [activeTab, setActiveTab] = useState<"graph" | "timeline" | "risks">("graph");

  useEffect(() => {
    fetchTwin();
  }, []);

  const fetchTwin = async () => {
    try {
      setLoading(true);
      const res = await fetch("http://127.0.0.1:8000/api/v1/digital-twin/TAX-IN-2024-8849");
      if (res.ok) {
        const data = await res.json();
        setTwinData(data);
        if (data.summary) {
          setExpenseVal(data.summary.total_deductible_expenses);
        }
      }
    } catch (err) {
      console.error("Failed to load digital twin", err);
    } finally {
      setLoading(false);
    }
  };

  const handleRecalculate = async () => {
    try {
      setRecalculating(true);
      const res = await fetch("http://127.0.0.1:8000/api/v1/digital-twin/recalculate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          taxpayer_id: "TAX-IN-2024-8849",
          modified_node_id: "NODE_EXPENSES",
          new_value: Number(expenseVal)
        })
      });
      if (res.ok) {
        const data = await res.json();
        setRecalcResult(data);
        fetchTwin();
      }
    } catch (err) {
      console.error("Recalculation error", err);
    } finally {
      setRecalculating(false);
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header Banner */}
        <div className="bg-[#1C1E5D] text-white p-6 rounded-2xl shadow-lg border border-[#2E2D8E] flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2 text-xs font-semibold text-accent uppercase tracking-wider mb-1">
              <Cpu className="w-4 h-4" />
              <span>Adaptive Tax Digital Twin • Continuous Synchronization</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight">Taxpayer Digital Twin</h1>
            <p className="text-sm text-slate-300 mt-1">
              State-machine representation linking bank transactions, invoices, Bare Act provisions, and real-time tax liabilities.
            </p>
          </div>
          <div className="flex items-center space-x-3">
            <div className="bg-[#141544] px-4 py-2 rounded-xl border border-[#2E2D8E] text-right">
              <span className="text-[10px] uppercase font-mono text-slate-400 block">Digital Twin Health</span>
              <span className="text-lg font-bold text-emerald-400">94.5% Optimal</span>
            </div>
            <button
              onClick={fetchTwin}
              disabled={loading}
              className="p-2.5 bg-[#2E2D8E] hover:bg-[#3B38A8] text-white rounded-xl transition shadow"
              title="Refresh State"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </button>
          </div>
        </div>

        {/* Profile & KPI Summary */}
        {twinData && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Assessee Entity</span>
              <div className="text-base font-bold text-slate-900 mt-1">{twinData.profile.name}</div>
              <div className="flex items-center space-x-2 mt-2 text-xs text-slate-500 font-mono">
                <span className="bg-slate-100 px-2 py-0.5 rounded">PAN: {twinData.profile.pan}</span>
                <span className="bg-slate-100 px-2 py-0.5 rounded">AY: {twinData.profile.assessment_year}</span>
              </div>
            </div>

            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Gross Turnover (S.28)</span>
              <div className="text-xl font-bold text-slate-900 mt-1">
                ₹{twinData.summary.gross_turnover.toLocaleString("en-IN")}
              </div>
              <span className="text-xs text-emerald-600 font-medium flex items-center mt-2">
                <TrendingUp className="w-3.5 h-3.5 mr-1" /> Reconciled with GSTR-1
              </span>
            </div>

            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Allowable Expenses (PGBP)</span>
              <div className="text-xl font-bold text-slate-900 mt-1">
                ₹{twinData.summary.total_deductible_expenses.toLocaleString("en-IN")}
              </div>
              <span className="text-xs text-slate-500 font-medium block mt-2">
                Sec 30 to 37(1) Compliant
              </span>
            </div>

            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Net Tax Payable (S.140A)</span>
              <div className="text-xl font-bold text-primary mt-1">
                ₹{twinData.summary.net_tax_payable.toLocaleString("en-IN")}
              </div>
              <span className="text-xs text-slate-500 font-medium block mt-2">
                After ₹{twinData.summary.tds_tcs_credits_available.toLocaleString("en-IN")} 26AS TDS Credits
              </span>
            </div>
          </div>
        )}

        {/* Reactive Recalculation Interactive Simulator */}
        <div className="bg-gradient-to-r from-slate-900 via-[#1C1E5D] to-slate-900 text-white p-6 rounded-2xl shadow-md border border-[#2E2D8E]">
          <div className="flex items-center space-x-2 text-accent text-xs font-bold uppercase tracking-wider mb-2">
            <Sparkles className="w-4 h-4" />
            <span>Reactive Downstream Invalidation Engine</span>
          </div>
          <h2 className="text-lg font-bold">Simulate Transaction / Expense Adjustment</h2>
          <p className="text-xs text-slate-300 mt-1">
            Change deductible expenses to test selective dependency graph invalidation without recomputing the entire profile.
          </p>

          <div className="mt-4 flex flex-col md:flex-row items-center gap-4">
            <div className="flex-1 w-full">
              <label className="text-xs font-semibold text-slate-300 block mb-1">
                Adjust Tax-Deductible Business Expenses (₹)
              </label>
              <input
                type="number"
                step="50000"
                value={expenseVal}
                onChange={(e) => setExpenseVal(Number(e.target.value))}
                className="w-full bg-[#141544] border border-[#2E2D8E] text-white px-4 py-2.5 rounded-xl font-mono text-sm focus:outline-none focus:ring-2 focus:ring-accent"
              />
            </div>
            <button
              onClick={handleRecalculate}
              disabled={recalculating}
              className="mt-5 md:mt-0 px-6 py-2.5 bg-accent hover:bg-accent-hover text-white font-semibold text-sm rounded-xl transition shadow flex items-center space-x-2 shrink-0"
            >
              <RefreshCw className={`w-4 h-4 ${recalculating ? "animate-spin" : ""}`} />
              <span>{recalculating ? "Propagating..." : "Trigger Reactive DAG Update"}</span>
            </button>
          </div>

          {recalcResult && (
            <div className="mt-4 p-4 bg-[#141544]/80 rounded-xl border border-accent/40 flex flex-wrap items-center justify-between gap-4 text-xs">
              <div>
                <span className="text-slate-400 block">Invalidated Downstream Nodes:</span>
                <span className="font-mono text-accent font-semibold">
                  {recalcResult.downstream_nodes_invalidated.join(" → ")}
                </span>
              </div>
              <div>
                <span className="text-slate-400 block">Recalculated Tax Liability:</span>
                <span className="font-bold text-white text-sm">
                  ₹{recalcResult.recalculated_tax_liability.toLocaleString("en-IN")}
                </span>
              </div>
              <div>
                <span className="text-slate-400 block">Tax Difference:</span>
                <span className={`font-bold ${recalcResult.tax_difference <= 0 ? "text-emerald-400" : "text-amber-400"}`}>
                  {recalcResult.tax_difference <= 0 ? "-" : "+"}₹{Math.abs(recalcResult.tax_difference).toLocaleString("en-IN")}
                </span>
              </div>
              <div>
                <span className="text-slate-400 block">Computation Latency:</span>
                <span className="font-mono text-emerald-400 font-bold">{recalcResult.recalculation_time_ms} ms</span>
              </div>
            </div>
          )}
        </div>

        {/* Tab Navigation */}
        <div className="border-b border-slate-200 flex space-x-6 text-sm font-semibold">
          <button
            onClick={() => setActiveTab("graph")}
            className={`pb-3 flex items-center space-x-2 border-b-2 transition ${
              activeTab === "graph" ? "border-primary text-primary" : "border-transparent text-slate-500 hover:text-slate-900"
            }`}
          >
            <GitBranch className="w-4 h-4" />
            <span>Dependency Graph (DAG)</span>
          </button>
          <button
            onClick={() => setActiveTab("timeline")}
            className={`pb-3 flex items-center space-x-2 border-b-2 transition ${
              activeTab === "timeline" ? "border-primary text-primary" : "border-transparent text-slate-500 hover:text-slate-900"
            }`}
          >
            <Clock className="w-4 h-4" />
            <span>Event Timeline</span>
          </button>
          <button
            onClick={() => setActiveTab("risks")}
            className={`pb-3 flex items-center space-x-2 border-b-2 transition ${
              activeTab === "risks" ? "border-primary text-primary" : "border-transparent text-slate-500 hover:text-slate-900"
            }`}
          >
            <AlertTriangle className="w-4 h-4" />
            <span>Compliance & Risk State</span>
          </button>
        </div>

        {/* Tab 1: Dependency Graph Nodes & Edges */}
        {activeTab === "graph" && twinData && (
          <div className="space-y-4">
            <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
              <h3 className="text-base font-bold text-slate-900 mb-4 flex items-center space-x-2">
                <Layers className="w-4 h-4 text-primary" />
                <span>Deterministic Dependency Flow</span>
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {twinData.nodes.map((node: any) => (
                  <div key={node.id} className="p-4 rounded-xl border border-slate-200 bg-slate-50 hover:bg-slate-100/80 transition">
                    <div className="flex items-center justify-between text-[11px] font-mono text-slate-500">
                      <span>{node.node_type}</span>
                      <span className="text-emerald-600 font-semibold">ACTIVE</span>
                    </div>
                    <div className="text-sm font-bold text-slate-900 mt-1">{node.label}</div>
                    <div className="text-lg font-mono font-bold text-primary mt-2">
                      ₹{typeof node.value === "number" ? node.value.toLocaleString("en-IN") : node.value}
                    </div>
                    <div className="text-[10px] text-slate-400 mt-2">Synced: {node.last_updated}</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
              <h3 className="text-base font-bold text-slate-900 mb-3">Statutory Dependency Edges</h3>
              <div className="divide-y divide-slate-100">
                {twinData.edges.map((edge: any, idx: number) => (
                  <div key={idx} className="py-2.5 flex items-center justify-between text-xs">
                    <div className="flex items-center space-x-3">
                      <span className="font-mono bg-slate-100 px-2 py-0.5 rounded text-slate-700">{edge.source}</span>
                      <ArrowRight className="w-3.5 h-3.5 text-slate-400" />
                      <span className="font-mono bg-slate-100 px-2 py-0.5 rounded text-slate-700">{edge.target}</span>
                    </div>
                    <div className="flex items-center space-x-4">
                      <span className="text-slate-500 font-medium">{edge.relationship}</span>
                      <span className="bg-primary/10 text-primary px-2.5 py-0.5 rounded font-mono font-bold">
                        {edge.formula_or_section}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Tab 2: Timeline */}
        {activeTab === "timeline" && twinData && (
          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
            <h3 className="text-base font-bold text-slate-900 mb-4">Chronological Digital Twin Audit Events</h3>
            <div className="space-y-4">
              {twinData.timeline.map((event: any) => (
                <div key={event.event_id} className="flex items-start space-x-4 p-4 rounded-xl border border-slate-100 bg-slate-50">
                  <div className="w-9 h-9 rounded-full bg-primary/10 text-primary flex items-center justify-center font-bold text-xs shrink-0">
                    <FileText className="w-4 h-4" />
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-bold text-slate-900">{event.description}</span>
                      <span className="text-xs font-mono text-slate-500">{event.timestamp}</span>
                    </div>
                    <div className="flex items-center space-x-2 mt-2">
                      {event.affected_sections.map((sec: string, idx: number) => (
                        <span key={idx} className="bg-slate-200/60 text-slate-700 text-[10px] font-mono px-2 py-0.5 rounded">
                          {sec}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div className="text-right">
                    <span className="text-xs font-bold text-slate-900 block">
                      {event.impact_delta_tax < 0 ? "-" : "+"}₹{Math.abs(event.impact_delta_tax).toLocaleString("en-IN")}
                    </span>
                    <span className="text-[10px] text-emerald-600 font-semibold">{event.status}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Tab 3: Risks */}
        {activeTab === "risks" && twinData && (
          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
            <h3 className="text-base font-bold text-slate-900 mb-4">Real-Time Statutory Risk Flags</h3>
            <div className="space-y-4">
              {twinData.compliance_risks.map((risk: any) => (
                <div key={risk.id} className="p-4 rounded-xl border border-amber-200 bg-amber-50/50">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-mono font-bold bg-amber-200 text-amber-800 px-2 py-0.5 rounded">
                      {risk.section}
                    </span>
                    <span className="text-xs font-bold text-amber-700">{risk.severity} SEVERITY</span>
                  </div>
                  <div className="text-sm font-bold text-slate-900 mt-2">{risk.title}</div>
                  <p className="text-xs text-slate-600 mt-1">{risk.description}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
