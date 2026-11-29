"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  TrendingUp,
  CreditCard,
  AlertCircle,
  FileCheck2,
  Calendar,
  ArrowRight,
  ShieldAlert,
  Bot,
  Calculator,
  Receipt,
  FileSpreadsheet,
  CheckCircle2,
  Clock,
  ExternalLink
} from "lucide-react";
import { formatINR, formatCompactINR, formatDate } from "@/lib/formatters";
import { fetchApi } from "@/lib/api";

export default function DashboardPage() {
  const [tasks, setTasks] = useState<any[]>([]);
  const [findings, setFindings] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // Financial aggregates for active demo workspace
  const financialMetrics = {
    grossIncome: 1850000.0,
    standardDeduction: 75000.0,
    taxableIncome: 1775000.0,
    totalTaxLiability: 202800.0,
    tdsCreditsDeposited: 215400.0,
    netRefundClaimable: 12600.0,
    regimeChoice: "NEW",
    regimeSavings: 47000.0,
    complianceScore: "94/100",
  };

  useEffect(() => {
    async function loadData() {
      try {
        const [tasksData, findingsData] = await Promise.all([
          fetchApi<any[]>("/api/v1/compliance/tasks").catch(() => []),
          fetchApi<any[]>("/api/v1/compliance/findings").catch(() => []),
        ]);
        setTasks(tasksData);
        setFindings(findingsData);
      } catch (err) {
        console.error("Dashboard data load error:", err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-10">
      {/* Page Title & Context Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 pb-2 border-b border-slate-800">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <span>Executive Tax & Compliance Overview</span>
            <span className="text-xs bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-2 py-0.5 rounded font-mono font-medium">
              Verified Status
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Financial Year 2024-25 (Assessment Year 2025-26) • Governed by Finance (No. 2) Act, 2024
          </p>
        </div>

        {/* Quick Launch Buttons */}
        <div className="flex items-center space-x-2">
          <Link
            href="/computation"
            className="px-3 py-1.5 bg-brand hover:bg-brand-light text-white rounded text-xs font-semibold flex items-center space-x-1.5 shadow-sm transition-colors"
          >
            <Calculator className="w-3.5 h-3.5 text-accent" />
            <span>Compute Income Tax</span>
          </Link>
          <Link
            href="/analyst"
            className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded text-xs font-semibold flex items-center space-x-1.5 transition-colors"
          >
            <Bot className="w-3.5 h-3.5 text-accent" />
            <span>AI Research</span>
          </Link>
          <Link
            href="/gst"
            className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded text-xs font-semibold flex items-center space-x-1.5 transition-colors"
          >
            <Receipt className="w-3.5 h-3.5 text-blue-400" />
            <span>GST Reconcile</span>
          </Link>
        </div>
      </div>

      {/* KPI Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Card 1: Gross Income */}
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 shadow-sm">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-1">
            <span className="font-medium">Gross Total Income</span>
            <span className="text-[10px] bg-slate-800 text-slate-300 px-1.5 py-0.5 rounded font-mono">Sec 14</span>
          </div>
          <div className="text-2xl font-bold text-white font-mono tracking-tight">
            {formatINR(financialMetrics.grossIncome)}
          </div>
          <div className="text-[11px] text-slate-400 mt-2 flex items-center justify-between border-t border-slate-800/80 pt-2">
            <span>Std Deduction u/s 16(ia):</span>
            <span className="text-accent font-mono font-medium">-{formatINR(financialMetrics.standardDeduction)}</span>
          </div>
        </div>

        {/* Card 2: Total Tax Liability */}
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 shadow-sm">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-1">
            <span className="font-medium">Total Tax Liability</span>
            <span className="text-[10px] bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-1.5 py-0.5 rounded font-mono">
              New Regime
            </span>
          </div>
          <div className="text-2xl font-bold text-white font-mono tracking-tight">
            {formatINR(financialMetrics.totalTaxLiability)}
          </div>
          <div className="text-[11px] text-slate-400 mt-2 flex items-center justify-between border-t border-slate-800/80 pt-2">
            <span>Regime Advantage:</span>
            <span className="text-accent font-mono font-semibold">Saves {formatINR(financialMetrics.regimeSavings)}</span>
          </div>
        </div>

        {/* Card 3: TDS & Advance Tax Deposited */}
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 shadow-sm">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-1">
            <span className="font-medium">TDS Credits Deposited</span>
            <span className="text-[10px] bg-slate-800 text-slate-300 px-1.5 py-0.5 rounded font-mono">26AS / AIS</span>
          </div>
          <div className="text-2xl font-bold text-white font-mono tracking-tight">
            {formatINR(financialMetrics.tdsCreditsDeposited)}
          </div>
          <div className="text-[11px] text-slate-400 mt-2 flex items-center justify-between border-t border-slate-800/80 pt-2">
            <span>Net Refund Position:</span>
            <span className="text-accent font-mono font-semibold">+{formatINR(financialMetrics.netRefundClaimable)}</span>
          </div>
        </div>

        {/* Card 4: Compliance Health Score */}
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 shadow-sm">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-1">
            <span className="font-medium">Audit Compliance Score</span>
            <span className="text-[10px] bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-1.5 py-0.5 rounded font-mono">
              Low Risk
            </span>
          </div>
          <div className="text-2xl font-bold text-accent font-mono tracking-tight">
            {financialMetrics.complianceScore}
          </div>
          <div className="text-[11px] text-slate-400 mt-2 flex items-center justify-between border-t border-slate-800/80 pt-2">
            <span>Open Notices:</span>
            <span className="text-slate-200 font-medium">0 Nil</span>
          </div>
        </div>
      </div>

      {/* Analytics & Regime Comparison Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column (2 Cols): Regime Comparison & Income Heads */}
        <div className="lg:col-span-2 space-y-6">
          {/* Regime Comparative Visualizer */}
          <div className="bg-slate-900 border border-slate-800 rounded-lg p-5">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-sm font-semibold text-white">Statutory Regime Comparison (Section 115BAC vs Old)</h3>
                <p className="text-xs text-slate-400 mt-0.5">Objective comparison of total tax liability under Finance (No. 2) Act, 2024</p>
              </div>
              <Link href="/computation" className="text-xs text-accent hover:underline font-medium flex items-center space-x-1">
                <span>View Full Lineage</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            <div className="grid grid-cols-2 gap-4 bg-slate-950/60 p-4 rounded-lg border border-slate-800/80 mb-4">
              <div className="border-r border-slate-800 pr-4">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs font-semibold text-slate-300">Old Tax Regime</span>
                  <span className="text-[10px] text-slate-400 font-mono">Slabs 2.5L-10L</span>
                </div>
                <div className="text-xl font-bold text-slate-200 font-mono">₹2,49,800.00</div>
                <p className="text-[11px] text-slate-400 mt-1">Standard deduction: ₹50,000 • Full Chapter VI-A allowed</p>
              </div>

              <div className="pl-2">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs font-semibold text-emerald-400 flex items-center space-x-1">
                    <span>New Tax Regime (Optimal)</span>
                    <CheckCircle2 className="w-3.5 h-3.5 text-accent" />
                  </span>
                  <span className="text-[10px] bg-emerald-500/10 text-emerald-300 border border-emerald-500/20 px-1 py-0.5 rounded font-mono">
                    Sec 115BAC
                  </span>
                </div>
                <div className="text-xl font-bold text-accent font-mono">₹2,02,800.00</div>
                <p className="text-[11px] text-slate-400 mt-1">Standard deduction: ₹75,000 • Net Tax Savings: <strong className="text-white">₹47,000.00</strong></p>
              </div>
            </div>

            {/* Income Heads Breakdown Bar */}
            <div>
              <div className="flex items-center justify-between text-xs text-slate-300 font-medium mb-2">
                <span>Income Head Composition</span>
                <span className="font-mono text-slate-400">Total: ₹18.50 Lakhs</span>
              </div>
              <div className="h-3 w-full bg-slate-800 rounded-full flex overflow-hidden">
                <div className="h-full bg-accent" style={{ width: "80%" }} title="Salary (80%)"></div>
                <div className="h-full bg-blue-500" style={{ width: "12%" }} title="Capital Gains (12%)"></div>
                <div className="h-full bg-amber-500" style={{ width: "8%" }} title="Other Sources (8%)"></div>
              </div>
              <div className="flex items-center space-x-4 text-[11px] text-slate-400 mt-2">
                <span className="flex items-center space-x-1">
                  <span className="w-2 h-2 rounded-full bg-accent"></span>
                  <span>Salary Income (₹14.80 L)</span>
                </span>
                <span className="flex items-center space-x-1">
                  <span className="w-2 h-2 rounded-full bg-blue-500"></span>
                  <span>Capital Gains (₹2.22 L)</span>
                </span>
                <span className="flex items-center space-x-1">
                  <span className="w-2 h-2 rounded-full bg-amber-500"></span>
                  <span>Other Sources (₹1.48 L)</span>
                </span>
              </div>
            </div>
          </div>

          {/* Statutory Compliance Findings */}
          <div className="bg-slate-900 border border-slate-800 rounded-lg p-5">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-sm font-semibold text-white flex items-center space-x-2">
                  <ShieldAlert className="w-4 h-4 text-accent" />
                  <span>Audit & Risk Intelligence Findings</span>
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">Automated screening across 25+ statutory rules</p>
              </div>
              <Link href="/audit" className="text-xs text-accent hover:underline font-medium">
                View All Checks
              </Link>
            </div>

            <div className="space-y-3">
              {findings.slice(0, 3).map((f) => (
                <div key={f.id} className="p-3 bg-slate-950/40 border border-slate-800 rounded-md text-xs flex items-start justify-between">
                  <div className="space-y-1">
                    <div className="flex items-center space-x-2">
                      <span className={`px-1.5 py-0.5 rounded text-[10px] font-mono font-medium ${
                        f.severity === "CRITICAL"
                          ? "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                          : f.severity === "HIGH"
                          ? "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                          : "bg-blue-500/10 text-blue-400 border border-blue-500/20"
                      }`}>
                        {f.severity}
                      </span>
                      <span className="font-semibold text-slate-200">{f.title}</span>
                      {f.statutory_section && (
                        <span className="text-slate-400 font-mono text-[11px]">({f.statutory_section})</span>
                      )}
                    </div>
                    <p className="text-slate-400 text-[11px] leading-relaxed">{f.description}</p>
                  </div>
                  <span className="text-[10px] px-2 py-0.5 bg-slate-800 border border-slate-700 text-slate-300 rounded font-mono shrink-0 ml-4">
                    {f.status}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right Column (1 Col): Upcoming Deadlines & Document Health */}
        <div className="space-y-6">
          {/* Compliance Calendar */}
          <div className="bg-slate-900 border border-slate-800 rounded-lg p-5">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-semibold text-white flex items-center space-x-2">
                <Calendar className="w-4 h-4 text-accent" />
                <span>Statutory Deadlines</span>
              </h3>
              <Link href="/compliance" className="text-xs text-accent hover:underline font-medium">
                Calendar
              </Link>
            </div>

            <div className="space-y-3">
              {tasks.map((task) => (
                <div key={task.id} className="p-3 bg-slate-950/40 border border-slate-800 rounded-md text-xs">
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-semibold text-slate-200 truncate">{task.title}</span>
                    <span className="text-[10px] bg-slate-800 border border-slate-700 text-slate-300 px-1.5 py-0.5 rounded font-mono shrink-0">
                      {task.statutory_form || task.task_category}
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-[11px] text-slate-400 mt-2">
                    <span className="flex items-center space-x-1">
                      <Clock className="w-3 h-3 text-slate-400" />
                      <span>Due: {formatDate(task.due_date)}</span>
                    </span>
                    <span className={`font-mono text-[10px] font-medium ${
                      task.status === "COMPLETED" ? "text-accent" : "text-amber-400"
                    }`}>
                      {task.status}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Quick Access Card */}
          <div className="bg-gradient-to-br from-slate-900 to-brand-dark/50 border border-slate-800 rounded-lg p-5">
            <h3 className="text-sm font-semibold text-white mb-2">Legislative Amendments</h3>
            <p className="text-xs text-slate-400 mb-4 leading-relaxed">
              Track statutory changes under Finance (No. 2) Act, 2024 and transitional provisions for the upcoming Income-tax Act, 2025.
            </p>
            <Link
              href="/amendments"
              className="w-full bg-brand hover:bg-brand-light border border-brand text-white px-3 py-2 rounded text-xs font-semibold flex items-center justify-center space-x-2 transition-colors"
            >
              <span>Explore Section Diffs</span>
              <ArrowRight className="w-3.5 h-3.5 text-accent" />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}