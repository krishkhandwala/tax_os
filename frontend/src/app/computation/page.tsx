"use client";

import React, { useState } from "react";
import {
  Calculator,
  ArrowRight,
  CheckCircle2,
  AlertTriangle,
  RotateCcw,
  Download,
  Info,
  ChevronDown
} from "lucide-react";
import { formatINR } from "@/lib/formatters";
import { fetchApi } from "@/lib/api";

export default function TaxComputationPage() {
  const [financialYear, setFinancialYear] = useState("2024-25");
  const [regime, setRegime] = useState("COMPARE"); // "COMPARE", "NEW", "OLD"

  // Income Input Fields
  const [salary, setSalary] = useState(1850000);
  const [houseProperty, setHouseProperty] = useState(-200000); // 2L home loan loss
  const [pgbp, setPgbp] = useState(0);
  const [otherSources, setOtherSources] = useState(45000);

  // Capital Gains Fields (Finance Act No. 2 2024 cutoff)
  const [stcgPost, setStcgPost] = useState(50000);
  const [ltcgPost, setLtcgPost] = useState(225000);

  // Deductions
  const [sec80C, setSec80C] = useState(150000);
  const [sec80D, setSec80D] = useState(25000);
  const [sec80CCD1B, setSec80CCD1B] = useState(50000);
  const [sec80CCD2, setSec80CCD2] = useState(0);

  // Taxes Paid
  const [tdsPaid, setTdsPaid] = useState(215400);
  const [advanceTax, setAdvanceTax] = useState(0);

  // Results State
  const [loading, setLoading] = useState(false);
  const [calcResult, setCalcResult] = useState<any>(null);
  const [comparisonResult, setComparisonResult] = useState<any>(null);

  async function handleCompute() {
    setLoading(true);
    try {
      const payload = {
        financial_year: financialYear,
        regime: regime === "COMPARE" ? "NEW" : regime,
        salary_income: Number(salary) || 0,
        house_property_income: Number(houseProperty) || 0,
        business_profession_income: Number(pgbp) || 0,
        other_sources_income: Number(otherSources) || 0,
        capital_gains: {
          stcg_111a_post_july24: Number(stcgPost) || 0,
          ltcg_112a_post_july24: Number(ltcgPost) || 0,
        },
        deductions: {
          section_80c: Number(sec80C) || 0,
          section_80d_self: Number(sec80D) || 0,
          section_80ccd_1b: Number(sec80CCD1B) || 0,
          section_80ccd_2: Number(sec80CCD2) || 0,
        },
        tds_paid: Number(tdsPaid) || 0,
        advance_tax_paid: Number(advanceTax) || 0,
      };

      if (regime === "COMPARE") {
        const comp = await fetchApi<any>("/api/v1/tax/income/compare-regimes", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setComparisonResult(comp);
        setCalcResult(comp.new_regime_result);
      } else {
        const single = await fetchApi<any>("/api/v1/tax/income/compute", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setCalcResult(single);
        setComparisonResult(null);
      }
    } catch (err: any) {
      console.error("Computation error:", err);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="max-w-7xl mx-auto space-y-6 pb-12">
      {/* Header */}
      <div className="pb-3 border-b border-slate-800 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <Calculator className="w-5 h-5 text-emerald-400" />
            <span>Deterministic Income Tax Computation</span>
            <span className="text-[10px] bg-slate-800 border border-slate-700 text-slate-300 px-2 py-0.5 rounded font-mono font-medium">
              Zero-LLM Math
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Compliant with Finance (No. 2) Act, 2024 • Section 115BAC Slabs • Marginal Relief u/s 87A • Capital Gains Rationalization
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Input Parameters (5 Cols) */}
        <div className="lg:col-span-5 space-y-4">
          <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <span className="text-xs font-semibold text-slate-200 uppercase tracking-wider">
                1. Mode & Fiscal Period
              </span>
              <div className="flex items-center space-x-1 bg-slate-950 p-1 rounded border border-slate-800 text-[11px]">
                <button
                  onClick={() => setRegime("COMPARE")}
                  className={`px-2 py-0.5 rounded font-medium transition-colors ${
                    regime === "COMPARE" ? "bg-emerald-600 text-white" : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  Compare
                </button>
                <button
                  onClick={() => setRegime("NEW")}
                  className={`px-2 py-0.5 rounded font-medium transition-colors ${
                    regime === "NEW" ? "bg-emerald-600 text-white" : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  New
                </button>
                <button
                  onClick={() => setRegime("OLD")}
                  className={`px-2 py-0.5 rounded font-medium transition-colors ${
                    regime === "OLD" ? "bg-emerald-600 text-white" : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  Old
                </button>
              </div>
            </div>

            {/* Income Heads */}
            <div className="space-y-3">
              <span className="text-[10px] uppercase font-semibold text-slate-400 block tracking-wider">
                Heads of Income (INR)
              </span>

              <div>
                <label className="text-xs text-slate-300 block mb-1">Gross Salary (Section 17)</label>
                <input
                  type="number"
                  value={salary}
                  onChange={(e) => setSalary(Number(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 text-xs text-slate-100 font-mono focus:outline-none focus:border-emerald-500"
                />
              </div>

              <div>
                <label className="text-xs text-slate-300 block mb-1">
                  Income / (Loss) from House Property (Section 24)
                </label>
                <input
                  type="number"
                  value={houseProperty}
                  onChange={(e) => setHouseProperty(Number(e.target.value))}
                  placeholder="-200000 for self-occupied home loan loss"
                  className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 text-xs text-slate-100 font-mono focus:outline-none focus:border-emerald-500"
                />
                <span className="text-[10px] text-slate-500 mt-0.5 block">Max ₹2,00,000 loss deductible in Old Regime; disallowed in New.</span>
              </div>

              <div>
                <label className="text-xs text-slate-300 block mb-1">Income from Other Sources (Interest / Dividend)</label>
                <input
                  type="number"
                  value={otherSources}
                  onChange={(e) => setOtherSources(Number(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 text-xs text-slate-100 font-mono focus:outline-none focus:border-emerald-500"
                />
              </div>

              {/* Capital Gains (Post July 23, 2024) */}
              <div className="p-3 bg-slate-950/60 rounded border border-slate-800 space-y-2">
                <span className="text-[10px] font-semibold text-emerald-400 uppercase tracking-wider block">
                  Capital Gains (Post-July 23, 2024 Cutoff)
                </span>
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className="text-[11px] text-slate-400 block mb-1">STCG 111A (20%)</label>
                    <input
                      type="number"
                      value={stcgPost}
                      onChange={(e) => setStcgPost(Number(e.target.value))}
                      className="w-full bg-slate-900 border border-slate-800 rounded px-2.5 py-1 text-xs text-slate-100 font-mono focus:outline-none focus:border-emerald-500"
                    />
                  </div>
                  <div>
                    <label className="text-[11px] text-slate-400 block mb-1">LTCG 112A (12.5%)</label>
                    <input
                      type="number"
                      value={ltcgPost}
                      onChange={(e) => setLtcgPost(Number(e.target.value))}
                      className="w-full bg-slate-900 border border-slate-800 rounded px-2.5 py-1 text-xs text-slate-100 font-mono focus:outline-none focus:border-emerald-500"
                    />
                  </div>
                </div>
                <span className="text-[10px] text-slate-500 block">Exemption of ₹1,25,000 automatically applied to LTCG.</span>
              </div>

              {/* Chapter VI-A Deductions */}
              <div className="p-3 bg-slate-950/60 rounded border border-slate-800 space-y-2">
                <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block">
                  Chapter VI-A Deductions (Old Regime)
                </span>
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className="text-[11px] text-slate-400 block mb-1">Section 80C (Max 1.5L)</label>
                    <input
                      type="number"
                      value={sec80C}
                      onChange={(e) => setSec80C(Number(e.target.value))}
                      className="w-full bg-slate-900 border border-slate-800 rounded px-2.5 py-1 text-xs text-slate-100 font-mono focus:outline-none focus:border-emerald-500"
                    />
                  </div>
                  <div>
                    <label className="text-[11px] text-slate-400 block mb-1">Section 80D (Health)</label>
                    <input
                      type="number"
                      value={sec80D}
                      onChange={(e) => setSec80D(Number(e.target.value))}
                      className="w-full bg-slate-900 border border-slate-800 rounded px-2.5 py-1 text-xs text-slate-100 font-mono focus:outline-none focus:border-emerald-500"
                    />
                  </div>
                </div>
                <div>
                  <label className="text-[11px] text-slate-400 block mb-1">Section 80CCD(1B) NPS (Max 50k)</label>
                  <input
                    type="number"
                    value={sec80CCD1B}
                    onChange={(e) => setSec80CCD1B(Number(e.target.value))}
                    className="w-full bg-slate-900 border border-slate-800 rounded px-2.5 py-1 text-xs text-slate-100 font-mono focus:outline-none focus:border-emerald-500"
                  />
                </div>
              </div>

              {/* Taxes Paid */}
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="text-xs text-slate-300 block mb-1">TDS Credit (26AS)</label>
                  <input
                    type="number"
                    value={tdsPaid}
                    onChange={(e) => setTdsPaid(Number(e.target.value))}
                    className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 text-xs text-slate-100 font-mono focus:outline-none focus:border-emerald-500"
                  />
                </div>
                <div>
                  <label className="text-xs text-slate-300 block mb-1">Advance Tax</label>
                  <input
                    type="number"
                    value={advanceTax}
                    onChange={(e) => setAdvanceTax(Number(e.target.value))}
                    className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 text-xs text-slate-100 font-mono focus:outline-none focus:border-emerald-500"
                  />
                </div>
              </div>
            </div>

            <button
              onClick={handleCompute}
              disabled={loading}
              className="w-full py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded text-xs font-semibold flex items-center justify-center space-x-2 shadow-sm transition-colors mt-4"
            >
              {loading ? (
                <>
                  <span className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin"></span>
                  <span>Executing Calculation Rules...</span>
                </>
              ) : (
                <>
                  <Calculator className="w-3.5 h-3.5" />
                  <span>Execute Tax Computation</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Output & Breakdown Schedule (7 Cols) */}
        <div className="lg:col-span-7 space-y-4">
          {comparisonResult && (
            <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-800 mb-3">
                <span className="text-xs font-semibold text-white flex items-center space-x-1.5">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span>Regime Recommendation: {comparisonResult.recommended_regime} Regime</span>
                </span>
                <span className="text-xs font-mono font-bold text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-2 py-0.5 rounded">
                  Saves {formatINR(comparisonResult.tax_savings_amount)}
                </span>
              </div>
              <div className="grid grid-cols-2 gap-4 text-xs">
                <div className="p-3 bg-slate-950/50 rounded border border-slate-800">
                  <div className="text-slate-400 font-medium mb-1">Old Regime Liability</div>
                  <div className="text-lg font-bold text-slate-300 font-mono">
                    {formatINR(comparisonResult.old_regime_result.total_tax_liability)}
                  </div>
                  <div className="text-[11px] text-slate-500 mt-1">Std Ded: ₹50,000</div>
                </div>
                <div className="p-3 bg-emerald-950/20 rounded border border-emerald-800/40">
                  <div className="text-emerald-400 font-medium mb-1">New Regime Liability (Sec 115BAC)</div>
                  <div className="text-lg font-bold text-emerald-300 font-mono">
                    {formatINR(comparisonResult.new_regime_result.total_tax_liability)}
                  </div>
                  <div className="text-[11px] text-emerald-400/80 mt-1">Std Ded: ₹75,000</div>
                </div>
              </div>
            </div>
          )}

          {calcResult ? (
            <div className="bg-slate-900 border border-slate-800 rounded-lg p-5 space-y-5">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div>
                  <h3 className="text-sm font-semibold text-white">Computation Statement (FY {calcResult.financial_year})</h3>
                  <p className="text-[11px] text-slate-400 font-mono mt-0.5">{calcResult.statutory_governance}</p>
                </div>
                <span className="text-xs font-mono px-2 py-1 bg-slate-800 border border-slate-700 rounded text-slate-200">
                  {calcResult.regime} Regime
                </span>
              </div>

              {/* Summary Table */}
              <div className="space-y-2 text-xs">
                <div className="flex justify-between py-1.5 border-b border-slate-800/60">
                  <span className="text-slate-300">Gross Total Income (Heads of Income)</span>
                  <span className="font-mono font-semibold text-slate-200">{formatINR(calcResult.gross_total_income)}</span>
                </div>
                <div className="flex justify-between py-1.5 border-b border-slate-800/60">
                  <span className="text-slate-300">Less: Standard Deduction u/s 16(ia)</span>
                  <span className="font-mono text-emerald-400">-{formatINR(calcResult.standard_deduction)}</span>
                </div>
                <div className="flex justify-between py-1.5 border-b border-slate-800/60">
                  <span className="text-slate-300">Less: Chapter VI-A Deductions</span>
                  <span className="font-mono text-emerald-400">-{formatINR(calcResult.total_deductions_chapter_via)}</span>
                </div>
                <div className="flex justify-between py-2 border-b border-slate-700 font-semibold bg-slate-950/40 px-2 rounded">
                  <span className="text-white">Taxable Total Income</span>
                  <span className="font-mono text-emerald-400">{formatINR(calcResult.taxable_income)}</span>
                </div>

                <div className="flex justify-between py-1.5 border-b border-slate-800/60">
                  <span className="text-slate-300">Tax on Normal Slab Rates</span>
                  <span className="font-mono text-slate-200">{formatINR(calcResult.tax_on_slab_rates)}</span>
                </div>
                {calcResult.tax_on_special_rates > 0 && (
                  <div className="flex justify-between py-1.5 border-b border-slate-800/60">
                    <span className="text-slate-300">Tax on Special Rates (Sec 111A / 112A)</span>
                    <span className="font-mono text-slate-200">{formatINR(calcResult.tax_on_special_rates)}</span>
                  </div>
                )}
                {calcResult.rebate_87a > 0 && (
                  <div className="flex justify-between py-1.5 border-b border-slate-800/60">
                    <span className="text-slate-300">Less: Rebate under Section 87A</span>
                    <span className="font-mono text-emerald-400">-{formatINR(calcResult.rebate_87a)}</span>
                  </div>
                )}
                {calcResult.marginal_relief > 0 && (
                  <div className="flex justify-between py-1.5 border-b border-slate-800/60">
                    <span className="text-slate-300">Statutory Marginal Relief u/s 87A</span>
                    <span className="font-mono text-emerald-400">-{formatINR(calcResult.marginal_relief)}</span>
                  </div>
                )}
                <div className="flex justify-between py-1.5 border-b border-slate-800/60">
                  <span className="text-slate-300">Health & Education Cess (4%)</span>
                  <span className="font-mono text-slate-200">+{formatINR(calcResult.cess)}</span>
                </div>

                <div className="flex justify-between py-2.5 border-t border-slate-700 bg-slate-850 px-3 rounded text-sm font-bold">
                  <span className="text-white">Total Tax Liability</span>
                  <span className="font-mono text-white">{formatINR(calcResult.total_tax_liability)}</span>
                </div>

                <div className="flex justify-between py-1.5 border-b border-slate-800/60">
                  <span className="text-slate-300">Less: Prepaid Taxes (TDS / Advance Tax)</span>
                  <span className="font-mono text-slate-300">-{formatINR(calcResult.prepaid_taxes)}</span>
                </div>

                <div className="flex justify-between py-3 border-t-2 border-emerald-500/50 bg-emerald-950/20 px-3 rounded text-sm font-bold">
                  <span className="text-emerald-300">
                    {calcResult.is_refund ? "Net Refund Claimable" : "Net Tax Payable"}
                  </span>
                  <span className="font-mono text-emerald-400">{formatINR(calcResult.net_tax_or_refund)}</span>
                </div>
              </div>

              {/* Slabs Breakdown Table */}
              {calcResult.slab_breakdown && calcResult.slab_breakdown.length > 0 && (
                <div className="mt-4 pt-3 border-t border-slate-800">
                  <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                    Statutory Slab Breakdown Tree
                  </span>
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="text-slate-500 border-b border-slate-800 text-left text-[11px]">
                        <th className="pb-1.5 font-medium">Slab Range</th>
                        <th className="pb-1.5 font-medium text-right">Taxable in Slab</th>
                        <th className="pb-1.5 font-medium text-right">Rate</th>
                        <th className="pb-1.5 font-medium text-right">Tax</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60 font-mono">
                      {calcResult.slab_breakdown.map((s: any, idx: number) => (
                        <tr key={idx} className="text-slate-300">
                          <td className="py-1 text-slate-400">{s.slab_range}</td>
                          <td className="py-1 text-right">{formatINR(s.taxable_in_slab)}</td>
                          <td className="py-1 text-right">{s.rate_percent}%</td>
                          <td className="py-1 text-right text-slate-200">{formatINR(s.tax_amount)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-slate-900 border border-slate-800 rounded-lg p-12 text-center text-slate-400 space-y-2">
              <Calculator className="w-8 h-8 text-slate-600 mx-auto mb-2" />
              <div className="text-xs font-semibold text-slate-300">No Calculation Executed Yet</div>
              <p className="text-[11px] text-slate-500 max-w-sm mx-auto">
                Adjust the income heads and deductions on the left, then click &quot;Execute Tax Computation&quot; to view deterministic slab breakdowns.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
