"use client";

import React, { useState, useEffect } from "react";
import AppShell from "@/components/AppShell";
import {
  Sparkles,
  Calculator,
  ArrowRight,
  TrendingUp,
  TrendingDown,
  ShieldAlert,
  CheckCircle2,
  HelpCircle,
  FileText,
  DollarSign,
  Scale
} from "lucide-react";

export default function SimulationsPage() {
  const [scenarioType, setScenarioType] = useState<string>("CAPITAL_ASSET_PURCHASE");
  const [baseIncome, setBaseIncome] = useState<number>(5000000);
  const [assetCost, setAssetCost] = useState<number>(2000000);
  const [isMfg, setIsMfg] = useState<boolean>(true);
  const [daysUsed, setDaysUsed] = useState<number>(200);
  
  // Results
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any | null>(null);

  useEffect(() => {
    handleRunSimulation();
  }, [scenarioType]);

  const handleRunSimulation = async () => {
    try {
      setLoading(true);
      const res = await fetch("http://127.0.0.1:8000/api/v1/simulations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: `Simulated Decision: ${scenarioType}`,
          scenario_type: scenarioType,
          financial_year: "2024-25",
          base_income: Number(baseIncome),
          parameters: {
            asset_cost: Number(assetCost),
            is_manufacturing: isMfg,
            days_used_in_fy: Number(daysUsed)
          }
        })
      });
      if (res.ok) {
        const data = await res.json();
        setResult(data);
      }
    } catch (err) {
      console.error("Simulation failed", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div className="bg-[#1C1E5D] text-white p-6 rounded-2xl shadow-lg border border-[#2E2D8E] flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2 text-xs font-semibold text-accent uppercase tracking-wider mb-1">
              <Scale className="w-4 h-4" />
              <span>Counterfactual Tax Engine • What-If Decision Modeling</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight">Financial Scenario Simulator</h1>
            <p className="text-sm text-slate-300 mt-1">
              Evaluate alternative capital allocation, regime switches, and deductions with deterministic tax delta proofs.
            </p>
          </div>
        </div>

        {/* Configuration Controls */}
        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900">1. Select Decision Hypothesis</h2>
            <span className="text-xs text-slate-500 font-mono">Governed by Finance (No. 2) Act 2024</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <button
              onClick={() => setScenarioType("CAPITAL_ASSET_PURCHASE")}
              className={`p-4 rounded-xl border text-left transition ${
                scenarioType === "CAPITAL_ASSET_PURCHASE"
                  ? "border-primary bg-primary/5 ring-2 ring-primary/20"
                  : "border-slate-200 hover:bg-slate-50"
              }`}
            >
              <div className="font-bold text-sm text-slate-900">Capital Asset Purchase</div>
              <div className="text-xs text-slate-500 mt-1">
                Sec 32 Depreciation @ 15% + Sec 32(1)(iia) Additional Depreciation @ 20%
              </div>
            </button>

            <button
              onClick={() => setScenarioType("TAX_REGIME_SWITCH")}
              className={`p-4 rounded-xl border text-left transition ${
                scenarioType === "TAX_REGIME_SWITCH"
                  ? "border-primary bg-primary/5 ring-2 ring-primary/20"
                  : "border-slate-200 hover:bg-slate-50"
              }`}
            >
              <div className="font-bold text-sm text-slate-900">Old vs New Tax Regime</div>
              <div className="text-xs text-slate-500 mt-1">
                Section 115BAC comparison vs Chapter VI-A deductions & slab thresholds
              </div>
            </button>

            <button
              onClick={() => setScenarioType("INVESTMENT_80C_80CCD")}
              className={`p-4 rounded-xl border text-left transition ${
                scenarioType === "INVESTMENT_80C_80CCD"
                  ? "border-primary bg-primary/5 ring-2 ring-primary/20"
                  : "border-slate-200 hover:bg-slate-50"
              }`}
            >
              <div className="font-bold text-sm text-slate-900">80C + 80CCD(1B) Deployment</div>
              <div className="text-xs text-slate-500 mt-1">
                Optimize ₹1.5L in 80C + ₹50,000 in NPS Tier-1 tax shield
              </div>
            </button>
          </div>

          {/* Dynamic Parameters */}
          <div className="pt-2 grid grid-cols-1 md:grid-cols-4 gap-4">
            <div>
              <label className="text-xs font-semibold text-slate-600 block mb-1">Base Taxable Income (₹)</label>
              <input
                type="number"
                step="100000"
                value={baseIncome}
                onChange={(e) => setBaseIncome(Number(e.target.value))}
                className="w-full border border-slate-300 rounded-xl px-3.5 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            {scenarioType === "CAPITAL_ASSET_PURCHASE" && (
              <>
                <div>
                  <label className="text-xs font-semibold text-slate-600 block mb-1">Asset CapEx Cost (₹)</label>
                  <input
                    type="number"
                    step="100000"
                    value={assetCost}
                    onChange={(e) => setAssetCost(Number(e.target.value))}
                    className="w-full border border-slate-300 rounded-xl px-3.5 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-primary"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-600 block mb-1">Days Put to Use in FY</label>
                  <input
                    type="number"
                    value={daysUsed}
                    onChange={(e) => setDaysUsed(Number(e.target.value))}
                    className="w-full border border-slate-300 rounded-xl px-3.5 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-primary"
                  />
                </div>
                <div className="flex items-center space-x-2 pt-6">
                  <input
                    type="checkbox"
                    id="mfgCheck"
                    checked={isMfg}
                    onChange={(e) => setIsMfg(e.target.checked)}
                    className="w-4 h-4 rounded text-primary focus:ring-primary"
                  />
                  <label htmlFor="mfgCheck" className="text-xs font-semibold text-slate-700">
                    Manufacturing Unit (Eligible for 20% Addl Dep)
                  </label>
                </div>
              </>
            )}

            <div className="md:col-span-4 flex justify-end pt-2">
              <button
                onClick={handleRunSimulation}
                disabled={loading}
                className="bg-primary hover:bg-[#252875] text-white px-6 py-2.5 rounded-xl text-sm font-semibold transition shadow flex items-center space-x-2"
              >
                <Sparkles className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
                <span>{loading ? "Simulating..." : "Compute Counterfactual Comparison"}</span>
              </button>
            </div>
          </div>
        </div>

        {/* Results Overview */}
        {result && (
          <div className="space-y-6">
            {/* KPI Cards */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">
                  Baseline Tax Liability
                </span>
                <div className="text-xl font-bold text-slate-900 mt-1">
                  ₹{result.baseline_tax_liability.toLocaleString("en-IN")}
                </div>
                <span className="text-xs text-slate-500 mt-2 block">
                  Effective Rate: {result.effective_tax_rate_baseline}%
                </span>
              </div>

              <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">
                  Alternative Scenario Tax
                </span>
                <div className="text-xl font-bold text-primary mt-1">
                  ₹{result.alternative_tax_liability.toLocaleString("en-IN")}
                </div>
                <span className="text-xs text-slate-500 mt-2 block">
                  Effective Rate: {result.effective_tax_rate_alternative}%
                </span>
              </div>

              <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">
                  Tax Liability Differential
                </span>
                <div className="text-xl font-bold text-emerald-600 mt-1 flex items-center">
                  <TrendingDown className="w-5 h-5 mr-1" />
                  ₹{Math.abs(result.tax_savings_or_liability_delta).toLocaleString("en-IN")}
                </div>
                <span className="text-xs text-emerald-700 font-medium mt-2 block">Direct Tax Reduction</span>
              </div>

              <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">
                  First-Year Net Cash Flow
                </span>
                <div className="text-xl font-bold text-slate-900 mt-1">
                  ₹{result.cash_flow_net_impact.toLocaleString("en-IN")}
                </div>
                <span className="text-xs text-slate-500 mt-2 block">Capital Outlay Net of Tax Shield</span>
              </div>
            </div>

            {/* Side-by-side Table */}
            <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
              <h3 className="text-base font-bold text-slate-900 mb-4">Detailed Line-Item Comparison</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-semibold uppercase">
                    <tr>
                      <th className="px-4 py-3">Metric</th>
                      <th className="px-4 py-3 text-right">Baseline Position (₹)</th>
                      <th className="px-4 py-3 text-right">Alternative Hypothesis (₹)</th>
                      <th className="px-4 py-3 text-right">Differential (₹)</th>
                      <th className="px-4 py-3">Notes & Rules</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {result.metrics.map((m: any, idx: number) => (
                      <tr key={idx} className="hover:bg-slate-50">
                        <td className="px-4 py-3 font-semibold text-slate-900">{m.metric_name}</td>
                        <td className="px-4 py-3 text-right font-mono">₹{m.baseline.toLocaleString("en-IN")}</td>
                        <td className="px-4 py-3 text-right font-mono font-bold text-primary">
                          ₹{m.alternative.toLocaleString("en-IN")}
                        </td>
                        <td className="px-4 py-3 text-right font-mono text-emerald-600 font-bold">
                          {m.difference ? `₹${m.difference.toLocaleString("en-IN")}` : "-"}
                        </td>
                        <td className="px-4 py-3 text-slate-500 text-[11px]">{m.notes || "-"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Statutory Conditions & Recommendations */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-3">
                <h3 className="text-sm font-bold text-slate-900 flex items-center space-x-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  <span>Mandatory Statutory Conditions</span>
                </h3>
                <div className="space-y-2">
                  {result.eligibility_conditions.map((cond: any, idx: number) => (
                    <div key={idx} className="p-3 rounded-xl border border-slate-100 bg-slate-50 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="font-mono font-bold text-primary">{cond.section}</span>
                        <span className="text-[10px] bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded font-bold">
                          SATISFIED
                        </span>
                      </div>
                      <p className="text-slate-700 mt-1">{cond.condition_description}</p>
                      <span className="text-[10px] text-slate-400 mt-1 block">Citation: {cond.statutory_citation}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-3">
                <h3 className="text-sm font-bold text-slate-900 flex items-center space-x-2">
                  <ShieldAlert className="w-4 h-4 text-amber-600" />
                  <span>Compliance & Risk Governance</span>
                </h3>
                <div className="space-y-2">
                  {result.compliance_implications.map((imp: string, idx: number) => (
                    <div key={idx} className="p-2.5 bg-blue-50/60 rounded-xl border border-blue-100 text-xs text-slate-700">
                      • {imp}
                    </div>
                  ))}
                  {result.risk_factors.map((risk: string, idx: number) => (
                    <div key={idx} className="p-2.5 bg-amber-50 rounded-xl border border-amber-100 text-xs text-amber-800">
                      ⚠️ {risk}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
