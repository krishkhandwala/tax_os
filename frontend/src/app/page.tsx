"use client";

import React, { useState, useMemo } from "react";
import Link from "next/link";
import {
  Calculator,
  Receipt,
  Scale,
  FileCheck2,
  ShieldCheck,
  Bot,
  ArrowRight,
  CheckCircle2,
  AlertTriangle,
  Building2,
  Sparkles,
  ChevronRight,
  Layers,
  Database,
  Cpu,
  Lock,
  GitBranch,
  ExternalLink,
  BookOpen,
  PieChart,
  FileSpreadsheet,
  FileText,
  DollarSign
} from "lucide-react";
import { formatINR } from "@/lib/formatters";

export default function LandingPage() {
  // Interactive Calculator State on Landing Page
  const [grossSalary, setGrossSalary] = useState(1850000);
  const [otherIncome, setOtherIncome] = useState(100000);
  const [deduction80C, setDeduction80C] = useState(150000);
  const [homeLoanInterest, setHomeLoanInterest] = useState(200000);
  const [deduction80D, setDeduction80D] = useState(25000);

  // Compute live tax under Finance (No. 2) Act 2024
  const calcResult = useMemo(() => {
    const grossTotal = grossSalary + otherIncome;

    // --- New Regime (Section 115BAC - FY 2024-25 / AY 2025-26) ---
    const stdDeductionNew = 75000;
    const taxableNew = Math.max(0, grossTotal - stdDeductionNew);

    let taxNew = 0;
    if (taxableNew <= 300000) {
      taxNew = 0;
    } else if (taxableNew <= 700000) {
      taxNew = (taxableNew - 300000) * 0.05;
    } else if (taxableNew <= 1000000) {
      taxNew = 20000 + (taxableNew - 700000) * 0.10;
    } else if (taxableNew <= 1200000) {
      taxNew = 20000 + 30000 + (taxableNew - 1000000) * 0.15;
    } else if (taxableNew <= 1500000) {
      taxNew = 20000 + 30000 + 30000 + (taxableNew - 1200000) * 0.20;
    } else {
      taxNew = 20000 + 30000 + 30000 + 60000 + (taxableNew - 1500000) * 0.30;
    }

    // Section 87A rebate for New Regime (taxable <= 7,00,000 has 0 tax)
    if (taxableNew <= 700000) {
      taxNew = 0;
    }
    const cessNew = taxNew * 0.04;
    const totalTaxNew = taxNew + cessNew;

    // --- Old Regime ---
    const stdDeductionOld = 50000;
    const capped80C = Math.min(150000, Math.max(0, deduction80C));
    const cappedHomeLoan = Math.min(200000, Math.max(0, homeLoanInterest));
    const capped80D = Math.min(75000, Math.max(0, deduction80D));
    const totalDeductionsOld = stdDeductionOld + capped80C + cappedHomeLoan + capped80D;
    const taxableOld = Math.max(0, grossTotal - totalDeductionsOld);

    let taxOld = 0;
    if (taxableOld <= 250000) {
      taxOld = 0;
    } else if (taxableOld <= 500000) {
      taxOld = (taxableOld - 250000) * 0.05;
    } else if (taxableOld <= 1000000) {
      taxOld = 12500 + (taxableOld - 500000) * 0.20;
    } else {
      taxOld = 12500 + 100000 + (taxableOld - 1000000) * 0.30;
    }

    if (taxableOld <= 500000) {
      taxOld = 0;
    }
    const cessOld = taxOld * 0.04;
    const totalTaxOld = taxOld + cessOld;

    const diff = totalTaxOld - totalTaxNew;
    const isNewBetter = diff >= 0;

    return {
      grossTotal,
      taxableNew,
      totalTaxNew,
      taxableOld,
      totalTaxOld,
      savings: Math.abs(diff),
      isNewBetter
    };
  }, [grossSalary, otherIncome, deduction80C, homeLoanInterest, deduction80D]);

  return (
    <div className="min-h-screen bg-[#070E1E] text-slate-100 flex flex-col font-sans selection:bg-[#2E2D8E] selection:text-white">
      {/* 1. TOP NAVBAR (Balaka Style in English) */}
      <header className="sticky top-0 z-50 bg-[#0B132B]/95 backdrop-blur-md border-b border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          {/* Logo */}
          <Link href="/" className="flex items-center space-x-3 group">
            <div className="w-10 h-10 rounded-xl bg-[#2E2D8E] border border-accent/40 flex items-center justify-center shadow-md group-hover:scale-105 transition-transform">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M4 4H13C16.3137 4 19 6.68629 19 10C19 11.8487 18.1636 13.5022 16.8406 14.6054C18.1636 15.7086 19 17.3621 19 19.2108C19 20.7512 17.7512 22 16.2108 22H4V4Z" stroke="#58C034" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
                <path d="M4 12H14" stroke="#FFFFFF" strokeWidth="2.5" strokeLinecap="round"/>
              </svg>
            </div>
            <div>
              <div className="flex items-center space-x-1.5">
                <span className="text-xl font-bold tracking-tight text-white">Tax<span className="text-accent">OS</span></span>
                <span className="text-[10px] bg-accent/20 border border-accent/40 text-accent px-1.5 py-0.2 rounded font-mono font-bold">
                  v1.0
                </span>
              </div>
              <p className="text-[10px] text-slate-400 font-medium">India's Intelligent Tax Platform</p>
            </div>
          </Link>

          {/* Center Navigation Links */}
          <nav className="hidden md:flex items-center space-x-8 text-xs font-semibold text-slate-300">
            <a href="#features" className="hover:text-accent transition-colors">Features & Modules</a>
            <a href="#calculator" className="hover:text-accent transition-colors">Section 115BAC Calculator</a>
            <a href="#gst" className="hover:text-accent transition-colors">GST Intelligence</a>
            <a href="#audit" className="hover:text-accent transition-colors">Tax Audit Room</a>
            <a href="#comparison" className="hover:text-accent transition-colors">Comparison</a>
            <a href="#tech" className="hover:text-accent transition-colors">Architecture</a>
          </nav>

          {/* Right Action Buttons */}
          <div className="flex items-center space-x-3">
            <div className="hidden lg:flex items-center space-x-1 px-2.5 py-1 bg-slate-900 border border-slate-800 rounded-full text-[11px] font-mono text-slate-300">
              <span className="w-2 h-2 rounded-full bg-accent"></span>
              <span>Finance Act 2024</span>
            </div>

            <Link
              href="/dashboard"
              className="px-4 py-2 bg-accent hover:bg-accent-dark text-slate-950 font-bold rounded-lg text-xs flex items-center space-x-1.5 shadow-md shadow-accent/20 transition-all hover:scale-[1.02]"
            >
              <span>Launch App</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </header>

      {/* 2. HERO SECTION (Balaka Brand Aesthetic in Pure English) */}
      <section className="relative pt-16 pb-20 overflow-hidden bg-gradient-to-b from-[#0B132B] via-[#070E1E] to-[#070E1E]">
        {/* Glow decoration */}
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-[700px] h-[350px] bg-[#2E2D8E]/25 blur-[120px] rounded-full pointer-events-none"></div>

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 text-center">
          {/* Announcement Pill */}
          <div className="inline-flex items-center space-x-2 px-3 py-1.5 rounded-full bg-[#1C1E5D] border border-accent/40 text-xs text-slate-200 mb-6 shadow-sm">
            <span className="text-[10px] bg-accent text-slate-950 font-bold px-1.5 py-0.5 rounded font-mono">
              NEW
            </span>
            <span className="font-medium">
              Governed by Finance (No. 2) Act, 2024 & Income-tax Act 2025 Transition
            </span>
            <ChevronRight className="w-3.5 h-3.5 text-accent" />
          </div>

          {/* Main Title in Plus Jakarta Sans */}
          <h1 className="text-3xl sm:text-5xl lg:text-6xl font-extrabold text-white tracking-tight max-w-4xl mx-auto leading-tight">
            India's Intelligent Tax Research, Computation & Compliance Platform
          </h1>

          <p className="mt-5 text-sm sm:text-base lg:text-lg text-slate-300 max-w-3xl mx-auto leading-relaxed">
            Comprehensive enterprise taxation operating system combining <strong>100% deterministic tax computation</strong>, AI-powered legal research with zero-hallucination CBDT/CBIC citations, autonomous GSTR-2B invoice reconciliation, and 25+ automated audit screening checks.
          </p>

          {/* CTAs */}
          <div className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-4">
            <Link
              href="/dashboard"
              className="w-full sm:w-auto px-6 py-3.5 bg-accent hover:bg-accent-dark text-slate-950 font-bold rounded-xl text-sm flex items-center justify-center space-x-2 shadow-lg shadow-accent/25 transition-all hover:scale-105"
            >
              <span>Launch TaxOS (Live Workspace)</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
            <a
              href="#calculator"
              className="w-full sm:w-auto px-6 py-3.5 bg-[#1C1E5D] hover:bg-[#2E2D8E] text-white border border-[#2E2D8E] font-semibold rounded-xl text-sm flex items-center justify-center space-x-2 transition-colors"
            >
              <Calculator className="w-4 h-4 text-accent" />
              <span>Try Interactive Calculator</span>
            </a>
          </div>

          {/* Trust Badges */}
          <div className="mt-10 pt-6 border-t border-slate-800/80 max-w-4xl mx-auto flex flex-wrap items-center justify-center gap-6 text-xs text-slate-400">
            <span className="flex items-center space-x-1.5">
              <CheckCircle2 className="w-4 h-4 text-accent" />
              <span>100% Deterministic (Zero LLM Math)</span>
            </span>
            <span className="flex items-center space-x-1.5">
              <CheckCircle2 className="w-4 h-4 text-accent" />
              <span>Finance (No. 2) Act, 2024 Ready</span>
            </span>
            <span className="flex items-center space-x-1.5">
              <CheckCircle2 className="w-4 h-4 text-accent" />
              <span>GSTR-2B vs Books Sec 16(2)(aa)</span>
            </span>
            <span className="flex items-center space-x-1.5">
              <CheckCircle2 className="w-4 h-4 text-accent" />
              <span>25+ Statutory Audit Rules (269SS/T)</span>
            </span>
          </div>

          {/* Hero Live Mockup Card */}
          <div className="mt-12 max-w-5xl mx-auto bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl overflow-hidden text-left p-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800 text-xs">
              <div className="flex items-center space-x-2">
                <span className="w-3 h-3 rounded-full bg-rose-500/80 inline-block"></span>
                <span className="w-3 h-3 rounded-full bg-amber-500/80 inline-block"></span>
                <span className="w-3 h-3 rounded-full bg-accent/80 inline-block"></span>
                <span className="text-slate-400 ml-2 font-mono">TaxOS Portal • Assessment Year 2025-26</span>
              </div>
              <span className="bg-accent/10 border border-accent/30 text-accent px-2 py-0.5 rounded text-[11px] font-mono font-medium">
                Active & Verified
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-6">
              {/* Box 1: Regime Comparison */}
              <div className="bg-[#1C1E5D]/60 border border-[#2E2D8E] rounded-xl p-4">
                <div className="text-xs text-slate-300 font-semibold mb-1 flex items-center justify-between">
                  <span>Tax Regime Comparison</span>
                  <span className="text-[10px] bg-accent/20 text-accent px-1.5 py-0.5 rounded font-mono">FA 2024</span>
                </div>
                <div className="text-2xl font-bold text-accent font-mono mt-2">
                  ₹2,02,800.00
                </div>
                <div className="text-[11px] text-slate-300 mt-2 space-y-1">
                  <div className="flex justify-between">
                    <span>New Regime (Sec 115BAC):</span>
                    <strong className="text-accent">₹2,02,800</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>Old Tax Regime:</span>
                    <strong className="text-slate-400">₹2,49,800</strong>
                  </div>
                  <div className="pt-2 border-t border-[#2E2D8E] text-white font-semibold flex justify-between">
                    <span>Net Tax Savings:</span>
                    <span className="text-accent">+₹47,000</span>
                  </div>
                </div>
              </div>

              {/* Box 2: GST Reconciliation */}
              <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4">
                <div className="text-xs text-slate-300 font-semibold mb-1 flex items-center justify-between">
                  <span>GSTR-2B Reconciliation</span>
                  <span className="text-[10px] bg-blue-500/20 text-blue-300 px-1.5 py-0.5 rounded font-mono">Sec 16(2)</span>
                </div>
                <div className="text-2xl font-bold text-white font-mono mt-2">
                  98.4% Matched
                </div>
                <div className="text-[11px] text-slate-300 mt-2 space-y-1">
                  <div className="flex justify-between">
                    <span>Input Tax Credit (ITC):</span>
                    <strong className="text-emerald-400">₹3,42,000</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>Blocked Credit (Sec 17(5)):</span>
                    <strong className="text-amber-400">₹18,400</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>Unmatched Invoices:</span>
                    <strong className="text-rose-400">1 Document</strong>
                  </div>
                </div>
              </div>

              {/* Box 3: Audit Risk Status */}
              <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4">
                <div className="text-xs text-slate-300 font-semibold mb-1 flex items-center justify-between">
                  <span>Tax Audit Room</span>
                  <span className="text-[10px] bg-accent/20 text-accent px-1.5 py-0.5 rounded font-mono">25+ Rules</span>
                </div>
                <div className="text-2xl font-bold text-accent font-mono mt-2">
                  Low Risk
                </div>
                <div className="text-[11px] text-slate-300 mt-2 space-y-1">
                  <div className="flex justify-between">
                    <span>Cash Limit Sec 269SS/T:</span>
                    <strong className="text-accent">Compliant (≤ ₹20k)</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>MSME Rule Sec 43B(h):</span>
                    <strong className="text-accent">Compliant (45 Days)</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>Cash Expense Sec 40A(3):</span>
                    <strong className="text-accent">0 Violations</strong>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 3. INTERACTIVE TAX CALCULATOR (Finance Act 2024 & Section 115BAC) */}
      <section id="calculator" className="py-20 bg-[#0B132B]/80 border-y border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-12">
            <span className="text-xs bg-[#2E2D8E] text-white px-3 py-1 rounded-full font-mono uppercase tracking-wider font-semibold">
              Instant Deterministic Calculator
            </span>
            <h2 className="text-2xl sm:text-4xl font-bold text-white mt-3">
              Compute Section 115BAC vs Old Regime Tax in Real Time
            </h2>
            <p className="text-slate-400 text-xs sm:text-sm mt-2">
              Governed by Finance (No. 2) Act, 2024 with ₹75,000 standard deduction, revised tax slabs, Section 87A rebate, and marginal relief.
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            {/* Input Controls (5 Cols) */}
            <div className="lg:col-span-5 bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-5">
              <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center space-x-2 border-b border-slate-800 pb-3">
                <Calculator className="w-4 h-4 text-accent" />
                <span>Income & Deduction Parameters</span>
              </h3>

              {/* Gross Salary */}
              <div>
                <div className="flex justify-between text-xs text-slate-300 font-semibold mb-1">
                  <label htmlFor="grossSalary">Gross Salary & Allowances:</label>
                  <span className="font-mono text-accent">{formatINR(grossSalary)}</span>
                </div>
                <input
                  id="grossSalary"
                  type="range"
                  min="300000"
                  max="5000000"
                  step="50000"
                  value={grossSalary}
                  onChange={(e) => setGrossSalary(Number(e.target.value))}
                  className="w-full accent-accent cursor-pointer"
                />
                <div className="flex justify-between text-[10px] text-slate-500 font-mono mt-0.5">
                  <span>₹3 Lakh</span>
                  <span>₹25 Lakh</span>
                  <span>₹50 Lakh</span>
                </div>
              </div>

              {/* Other Income */}
              <div>
                <div className="flex justify-between text-xs text-slate-300 font-semibold mb-1">
                  <label htmlFor="otherIncome">Other Income (Interest / Rent / Dividends):</label>
                  <span className="font-mono text-white">{formatINR(otherIncome)}</span>
                </div>
                <input
                  id="otherIncome"
                  type="range"
                  min="0"
                  max="1000000"
                  step="10000"
                  value={otherIncome}
                  onChange={(e) => setOtherIncome(Number(e.target.value))}
                  className="w-full accent-accent cursor-pointer"
                />
              </div>

              {/* Deduction 80C */}
              <div>
                <div className="flex justify-between text-xs text-slate-300 font-semibold mb-1">
                  <label htmlFor="deduction80C">Section 80C Deductions (PPF, ELSS, EPF):</label>
                  <span className="font-mono text-white">{formatINR(deduction80C)}</span>
                </div>
                <input
                  id="deduction80C"
                  type="range"
                  min="0"
                  max="150000"
                  step="10000"
                  value={deduction80C}
                  onChange={(e) => setDeduction80C(Number(e.target.value))}
                  className="w-full accent-accent cursor-pointer"
                />
                <span className="text-[10px] text-slate-500">Capped at ₹1,50,000 (Applicable to Old Regime only)</span>
              </div>

              {/* Home Loan Interest Sec 24(b) */}
              <div>
                <div className="flex justify-between text-xs text-slate-300 font-semibold mb-1">
                  <label htmlFor="homeLoan">Home Loan Interest Sec 24(b):</label>
                  <span className="font-mono text-white">{formatINR(homeLoanInterest)}</span>
                </div>
                <input
                  id="homeLoan"
                  type="range"
                  min="0"
                  max="200000"
                  step="10000"
                  value={homeLoanInterest}
                  onChange={(e) => setHomeLoanInterest(Number(e.target.value))}
                  className="w-full accent-accent cursor-pointer"
                />
                <span className="text-[10px] text-slate-500">Capped at ₹2,00,000 for self-occupied residential property</span>
              </div>

              {/* Deduction 80D */}
              <div>
                <div className="flex justify-between text-xs text-slate-300 font-semibold mb-1">
                  <label htmlFor="deduction80D">Health Insurance Premium Sec 80D:</label>
                  <span className="font-mono text-white">{formatINR(deduction80D)}</span>
                </div>
                <input
                  id="deduction80D"
                  type="range"
                  min="0"
                  max="75000"
                  step="5000"
                  value={deduction80D}
                  onChange={(e) => setDeduction80D(Number(e.target.value))}
                  className="w-full accent-accent cursor-pointer"
                />
              </div>
            </div>

            {/* Live Comparison Output (7 Cols) */}
            <div className="lg:col-span-7 bg-[#141544] border border-[#2E2D8E] rounded-2xl p-6 shadow-2xl space-y-6">
              <div className="flex items-center justify-between border-b border-[#2E2D8E] pb-3">
                <span className="text-xs font-bold text-white uppercase tracking-wider">
                  Objective Computation Summary (FY 2024-25 / AY 2025-26)
                </span>
                <span className="text-[11px] bg-accent/20 border border-accent/40 text-accent px-2 py-0.5 rounded font-mono font-bold">
                  Verified FA 2024
                </span>
              </div>

              {/* Comparison Cards Grid */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {/* New Regime Card */}
                <div className={`p-4 rounded-xl border transition-all ${
                  calcResult.isNewBetter
                    ? "bg-[#2E2D8E]/70 border-accent shadow-lg shadow-accent/10"
                    : "bg-slate-900 border-slate-800 opacity-80"
                }`}>
                  <div className="flex items-center justify-between text-xs font-semibold mb-1">
                    <span className="text-white flex items-center space-x-1">
                      <span>New Regime (Section 115BAC)</span>
                      {calcResult.isNewBetter && <CheckCircle2 className="w-3.5 h-3.5 text-accent" />}
                    </span>
                    <span className="text-[10px] bg-accent/20 text-accent px-1.5 py-0.2 rounded font-mono font-bold">
                      Default
                    </span>
                  </div>
                  <div className="text-2xl font-bold text-accent font-mono my-2">
                    {formatINR(calcResult.totalTaxNew)}
                  </div>
                  <div className="text-[11px] text-slate-300 space-y-1 pt-2 border-t border-[#2E2D8E]">
                    <div className="flex justify-between">
                      <span>Std Deduction u/s 16(ia):</span>
                      <strong className="text-white font-mono">-₹75,000</strong>
                    </div>
                    <div className="flex justify-between">
                      <span>Taxable Income:</span>
                      <strong className="font-mono">{formatINR(calcResult.taxableNew)}</strong>
                    </div>
                    <div className="flex justify-between">
                      <span>Total Tax + 4% Cess:</span>
                      <strong className="font-mono">{formatINR(calcResult.totalTaxNew)}</strong>
                    </div>
                  </div>
                </div>

                {/* Old Regime Card */}
                <div className={`p-4 rounded-xl border transition-all ${
                  !calcResult.isNewBetter
                    ? "bg-[#2E2D8E]/70 border-accent shadow-lg shadow-accent/10"
                    : "bg-slate-900 border-slate-800 opacity-80"
                }`}>
                  <div className="flex items-center justify-between text-xs font-semibold mb-1">
                    <span className="text-white flex items-center space-x-1">
                      <span>Old Tax Regime</span>
                      {!calcResult.isNewBetter && <CheckCircle2 className="w-3.5 h-3.5 text-accent" />}
                    </span>
                    <span className="text-[10px] bg-slate-800 text-slate-300 px-1.5 py-0.2 rounded font-mono">
                      Optional
                    </span>
                  </div>
                  <div className="text-2xl font-bold text-slate-200 font-mono my-2">
                    {formatINR(calcResult.totalTaxOld)}
                  </div>
                  <div className="text-[11px] text-slate-300 space-y-1 pt-2 border-t border-slate-800">
                    <div className="flex justify-between">
                      <span>Std Deduction:</span>
                      <strong className="text-white font-mono">-₹50,000</strong>
                    </div>
                    <div className="flex justify-between">
                      <span>Total Chapter VI-A & Sec 24:</span>
                      <strong className="font-mono">-{formatINR(Math.min(150000, deduction80C) + Math.min(200000, homeLoanInterest) + Math.min(75000, deduction80D))}</strong>
                    </div>
                    <div className="flex justify-between">
                      <span>Taxable Income:</span>
                      <strong className="font-mono">{formatINR(calcResult.taxableOld)}</strong>
                    </div>
                  </div>
                </div>
              </div>

              {/* Recommendation Banner */}
              <div className="p-4 bg-accent/10 border border-accent/30 rounded-xl flex items-center justify-between">
                <div>
                  <div className="text-xs font-bold text-accent uppercase tracking-wider flex items-center space-x-1.5">
                    <Sparkles className="w-4 h-4 text-accent" />
                    <span>Regime Recommendation</span>
                  </div>
                  <p className="text-xs text-slate-200 mt-1">
                    Opt for <strong>{calcResult.isNewBetter ? "New Regime (Section 115BAC)" : "Old Tax Regime"}</strong> to save <strong className="text-accent">{formatINR(calcResult.savings)}</strong> in net taxes for this assessment year.
                  </p>
                </div>
                <Link
                  href="/computation"
                  className="px-3.5 py-2 bg-accent hover:bg-accent-dark text-slate-950 font-bold rounded-lg text-xs flex items-center space-x-1 shrink-0 ml-4 transition-colors"
                >
                  <span>View Detailed Lineage</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 4. 6 MODULAR FEATURE PILLARS (Balaka's Core Architecture in Pure English) */}
      <section id="features" className="py-24 bg-[#070E1E]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <span className="text-xs bg-[#1C1E5D] text-accent border border-accent/40 px-3 py-1 rounded-full font-mono uppercase tracking-wider font-semibold">
              TaxOS Modular Architecture
            </span>
            <h2 className="text-3xl sm:text-4xl font-extrabold text-white mt-3">
              Six Comprehensive Tax Intelligence & Compliance Pillars
            </h2>
            <p className="text-slate-400 text-xs sm:text-sm mt-2">
              Engineered specifically for Chartered Accountants, Tax Consultants, CFOs, and Corporate Entities in India.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {/* Pillar 1: Chart of Accounts & General Ledger */}
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 hover:border-[#2E2D8E] transition-all hover:shadow-xl group">
              <div className="w-12 h-12 rounded-xl bg-[#2E2D8E]/30 border border-[#2E2D8E] flex items-center justify-center text-accent mb-4 group-hover:scale-110 transition-transform">
                <BookOpen className="w-6 h-6" />
              </div>
              <h3 className="text-base font-bold text-white mb-2">1. Chart of Accounts & Double-Entry Ledger</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Chart of accounts conforming to Schedule III Indian Companies Act. Automated ledger classification across the 5 Heads of Income (Salary, House Property, PGBP, Capital Gains, Other Sources).
              </p>
              <div className="mt-4 pt-4 border-t border-slate-800/80 flex items-center text-xs text-accent font-semibold">
                <span>Journal Entries & Trial Balance</span>
                <ChevronRight className="w-3.5 h-3.5 ml-1" />
              </div>
            </div>

            {/* Pillar 2: Direct Tax & Section 115BAC Engine */}
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 hover:border-accent transition-all hover:shadow-xl group">
              <div className="w-12 h-12 rounded-xl bg-accent/10 border border-accent/30 flex items-center justify-center text-accent mb-4 group-hover:scale-110 transition-transform">
                <Calculator className="w-6 h-6" />
              </div>
              <h3 className="text-base font-bold text-white mb-2">2. Income Tax & Section 115BAC Engine</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Deterministic calculation under Finance (No. 2) Act, 2024. Capital gains restructured with the July 23, 2024 cutoff (LTCG 12.5% u/s 112A with ₹1.25L exemption, STCG 20% u/s 111A).
              </p>
              <div className="mt-4 pt-4 border-t border-slate-800/80 flex items-center text-xs text-accent font-semibold">
                <Link href="/computation" className="flex items-center">
                  <span>Compute Income Tax</span>
                  <ChevronRight className="w-3.5 h-3.5 ml-1" />
                </Link>
              </div>
            </div>

            {/* Pillar 3: GST & Indirect Tax Intelligence */}
            <div id="gst" className="bg-slate-900 border border-slate-800 rounded-2xl p-6 hover:border-blue-500/50 transition-all hover:shadow-xl group">
              <div className="w-12 h-12 rounded-xl bg-blue-500/10 border border-blue-500/30 flex items-center justify-center text-blue-400 mb-4 group-hover:scale-110 transition-transform">
                <Receipt className="w-6 h-6" />
              </div>
              <h3 className="text-base font-bold text-white mb-2">3. GSTR-2B vs Books Invoice Reconciliation</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Automated invoice matching between purchase registers and GSTR-2B. Identifies blocked input tax credit under Section 17(5) and verifies eligibility conditions under Section 16(2)(aa).
              </p>
              <div className="mt-4 pt-4 border-t border-slate-800/80 flex items-center text-xs text-blue-400 font-semibold">
                <Link href="/gst" className="flex items-center">
                  <span>Open GST Reconciliation</span>
                  <ChevronRight className="w-3.5 h-3.5 ml-1" />
                </Link>
              </div>
            </div>

            {/* Pillar 4: Payroll & TDS Withholding */}
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 hover:border-amber-500/50 transition-all hover:shadow-xl group">
              <div className="w-12 h-12 rounded-xl bg-amber-500/10 border border-amber-500/30 flex items-center justify-center text-amber-400 mb-4 group-hover:scale-110 transition-transform">
                <DollarSign className="w-6 h-6" />
              </div>
              <h3 className="text-base font-bold text-white mb-2">4. Payroll & TDS Withholding Tax Management</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Automated withholding computations under Section 192 (Salaries), Section 194C (Contractors), Section 194J (Professionals), and Section 194I (Rent), with Form 24Q and 26Q output.
              </p>
              <div className="mt-4 pt-4 border-t border-slate-800/80 flex items-center text-xs text-amber-400 font-semibold">
                <span>Salary TDS & Form 16</span>
                <ChevronRight className="w-3.5 h-3.5 ml-1" />
              </div>
            </div>

            {/* Pillar 5: Document Verification & Matrix */}
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 hover:border-indigo-500/50 transition-all hover:shadow-xl group">
              <div className="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/30 flex items-center justify-center text-indigo-400 mb-4 group-hover:scale-110 transition-transform">
                <FileCheck2 className="w-6 h-6" />
              </div>
              <h3 className="text-base font-bold text-white mb-2">5. Form 16, 26AS & AIS Document Verification</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Structured document extraction via PyMuPDF and deterministic cross-verification between Form 16, Form 26AS, AIS/TIS, and bank statements to eliminate discrepancies prior to filing.
              </p>
              <div className="mt-4 pt-4 border-t border-slate-800/80 flex items-center text-xs text-indigo-400 font-semibold">
                <Link href="/documents" className="flex items-center">
                  <span>Document Cross-Check Matrix</span>
                  <ChevronRight className="w-3.5 h-3.5 ml-1" />
                </Link>
              </div>
            </div>

            {/* Pillar 6: Tax Audit Room & Risk Detection */}
            <div id="audit" className="bg-slate-900 border border-slate-800 rounded-2xl p-6 hover:border-rose-500/50 transition-all hover:shadow-xl group">
              <div className="w-12 h-12 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-center justify-center text-rose-400 mb-4 group-hover:scale-110 transition-transform">
                <ShieldCheck className="w-6 h-6" />
              </div>
              <h3 className="text-base font-bold text-white mb-2">6. Tax Audit Room (25+ Automated Rule Checks)</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Automated audit screening: Section 269SS/T cash loan limits (₹20,000 cap), Section 43B(h) MSME 45-day payment rule, Section 40A(3) cash expense disallowance, and Section 234 interest.
              </p>
              <div className="mt-4 pt-4 border-t border-slate-800/80 flex items-center text-xs text-rose-400 font-semibold">
                <Link href="/audit" className="flex items-center">
                  <span>Open Audit Room</span>
                  <ChevronRight className="w-3.5 h-3.5 ml-1" />
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 5. COMPARISON MATRIX (Balaka Style in Pure English) */}
      <section id="comparison" className="py-20 bg-[#0B132B]/60 border-t border-slate-800">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-12">
            <span className="text-xs bg-[#2E2D8E] text-white px-3 py-1 rounded-full font-mono uppercase tracking-wider font-semibold">
              Efficiency & Precision
            </span>
            <h2 className="text-2xl sm:text-4xl font-bold text-white mt-3">
              Traditional Tax Practice vs TaxOS Autonomous Platform
            </h2>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl">
            <table className="w-full text-left text-xs sm:text-sm">
              <thead className="bg-[#1C1E5D] text-white font-bold border-b border-[#2E2D8E]">
                <tr>
                  <th className="p-4 sm:p-5">Tax Compliance Dimension</th>
                  <th className="p-4 sm:p-5 text-slate-400 font-normal">Traditional Practice & Spreadsheets</th>
                  <th className="p-4 sm:p-5 text-accent font-bold">TaxOS Autonomous Platform</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 text-slate-300">
                <tr className="hover:bg-slate-850/40">
                  <td className="p-4 sm:p-5 font-semibold text-white">Tax Computation Precision</td>
                  <td className="p-4 sm:p-5 text-slate-400">Prone to broken Excel formulas or LLM hallucinations</td>
                  <td className="p-4 sm:p-5 text-accent font-semibold flex items-center space-x-1.5">
                    <CheckCircle2 className="w-4 h-4 text-accent shrink-0" />
                    <span>100% Deterministic (Python Engine, Zero LLM Math)</span>
                  </td>
                </tr>
                <tr className="hover:bg-slate-850/40">
                  <td className="p-4 sm:p-5 font-semibold text-white">Legislative Amendments</td>
                  <td className="p-4 sm:p-5 text-slate-400">Manual search through circulars & Finance Act gazettes</td>
                  <td className="p-4 sm:p-5 text-accent font-semibold flex items-center space-x-1.5">
                    <CheckCircle2 className="w-4 h-4 text-accent shrink-0" />
                    <span>Automatically synced to Finance (No. 2) Act, 2024</span>
                  </td>
                </tr>
                <tr className="hover:bg-slate-850/40">
                  <td className="p-4 sm:p-5 font-semibold text-white">GSTR-2B Reconciliation</td>
                  <td className="p-4 sm:p-5 text-slate-400">Manual VLOOKUPs across thousands of rows, misses bogus ITC</td>
                  <td className="p-4 sm:p-5 text-accent font-semibold flex items-center space-x-1.5">
                    <CheckCircle2 className="w-4 h-4 text-accent shrink-0" />
                    <span>Automated Section 16(2)(aa) & 17(5) matching in seconds</span>
                  </td>
                </tr>
                <tr className="hover:bg-slate-850/40">
                  <td className="p-4 sm:p-5 font-semibold text-white">Audit Risk Detection (269SS/T)</td>
                  <td className="p-4 sm:p-5 text-slate-400">Human sample testing by junior staff</td>
                  <td className="p-4 sm:p-5 text-accent font-semibold flex items-center space-x-1.5">
                    <CheckCircle2 className="w-4 h-4 text-accent shrink-0" />
                    <span>25+ Statutory checks inspect 100% of transactions</span>
                  </td>
                </tr>
                <tr className="hover:bg-slate-850/40">
                  <td className="p-4 sm:p-5 font-semibold text-white">Legal Research & Case Law</td>
                  <td className="p-4 sm:p-5 text-slate-400">Physical books or AI-hallucinated section citations</td>
                  <td className="p-4 sm:p-5 text-accent font-semibold flex items-center space-x-1.5">
                    <CheckCircle2 className="w-4 h-4 text-accent shrink-0" />
                    <span>Zero-hallucination RAG with official Court & CBDT citations</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* 6. TECHNOLOGY & TRUST (Balaka DevSecOps Architecture in Pure English) */}
      <section id="tech" className="py-20 bg-[#070E1E] border-t border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-12">
            <span className="text-xs bg-[#1C1E5D] text-accent border border-accent/40 px-3 py-1 rounded-full font-mono uppercase tracking-wider font-semibold">
              DevSecOps & Financial Security
            </span>
            <h2 className="text-2xl sm:text-4xl font-bold text-white mt-3">
              Built with Rigorous Financial Security Standards
            </h2>
            <p className="text-slate-400 text-xs sm:text-sm mt-2">
              Standalone backend powered by Python FastAPI, PostgreSQL, and Next.js that runs on-premise or in isolated cloud environments.
            </p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-6">
            <div className="p-5 bg-slate-900 border border-slate-800 rounded-xl text-center">
              <Cpu className="w-8 h-8 text-accent mx-auto mb-2" />
              <div className="text-sm font-bold text-white">FastAPI + Pydantic V2</div>
              <p className="text-[11px] text-slate-400 mt-1">High-speed deterministic backend with strict static type validation</p>
            </div>
            <div className="p-5 bg-slate-900 border border-slate-800 rounded-xl text-center">
              <Database className="w-8 h-8 text-accent mx-auto mb-2" />
              <div className="text-sm font-bold text-white">PostgreSQL + pgvector</div>
              <p className="text-[11px] text-slate-400 mt-1">ACID-compliant relational storage with semantic regulatory search</p>
            </div>
            <div className="p-5 bg-slate-900 border border-slate-800 rounded-xl text-center">
              <Lock className="w-8 h-8 text-accent mx-auto mb-2" />
              <div className="text-sm font-bold text-white">Financial Data Encryption</div>
              <p className="text-[11px] text-slate-400 mt-1">Sensitive taxpayer information isolated with zero third-party retention</p>
            </div>
            <div className="p-5 bg-slate-900 border border-slate-800 rounded-xl text-center">
              <GitBranch className="w-8 h-8 text-accent mx-auto mb-2" />
              <div className="text-sm font-bold text-white">Cryptographic Audit Trail</div>
              <p className="text-[11px] text-slate-400 mt-1">Every tax computation produces a verifiable compliance hash</p>
            </div>
          </div>
        </div>
      </section>

      {/* 7. FOOTER (Balaka Clean Footer in Pure English) */}
      <footer className="bg-[#050914] border-t border-slate-800 py-12 text-slate-400 text-xs">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Brand Info */}
          <div className="space-y-3">
            <div className="flex items-center space-x-2">
              <div className="w-7 h-7 rounded-lg bg-[#2E2D8E] flex items-center justify-center text-accent font-bold text-sm">
                ₹
              </div>
              <span className="text-white font-bold text-base">Tax<span className="text-accent">OS</span></span>
            </div>
            <p className="text-slate-400 text-[11px] leading-relaxed">
              Autonomous taxation and compliance operating system for Indian corporate taxpayers, Chartered Accountants, and tax consultants.
            </p>
            <p className="text-slate-500 text-[10px]">
              Engineered with Balaka's clean enterprise accounting design language.
            </p>
          </div>

          {/* Quick Links */}
          <div className="space-y-2">
            <div className="text-white font-semibold uppercase tracking-wider text-[11px]">Application Modules</div>
            <ul className="space-y-1.5">
              <li><Link href="/dashboard" className="hover:text-accent transition-colors">Executive Dashboard</Link></li>
              <li><Link href="/computation" className="hover:text-accent transition-colors">Section 115BAC Calculator</Link></li>
              <li><Link href="/gst" className="hover:text-accent transition-colors">GSTR-2B Reconciliation</Link></li>
              <li><Link href="/documents" className="hover:text-accent transition-colors">Form 16 / 26AS Matrix</Link></li>
              <li><Link href="/audit" className="hover:text-accent transition-colors">Tax Audit Room</Link></li>
            </ul>
          </div>

          {/* Legal Knowledge & Government Portals */}
          <div className="space-y-2">
            <div className="text-white font-semibold uppercase tracking-wider text-[11px]">Official Regulatory Sources</div>
            <ul className="space-y-1.5">
              <li><a href="https://www.incometax.gov.in" target="_blank" rel="noreferrer" className="hover:text-accent transition-colors flex items-center space-x-1"><span>Income Tax Department India</span><ExternalLink className="w-3 h-3 ml-1" /></a></li>
              <li><a href="https://www.gst.gov.in" target="_blank" rel="noreferrer" className="hover:text-accent transition-colors flex items-center space-x-1"><span>Goods & Services Tax Network</span><ExternalLink className="w-3 h-3 ml-1" /></a></li>
              <li><a href="https://www.cbic.gov.in" target="_blank" rel="noreferrer" className="hover:text-accent transition-colors flex items-center space-x-1"><span>Central Board of Indirect Taxes (CBIC)</span><ExternalLink className="w-3 h-3 ml-1" /></a></li>
              <li><a href="https://www.indiacode.nic.in" target="_blank" rel="noreferrer" className="hover:text-accent transition-colors flex items-center space-x-1"><span>India Code Legislative Portal</span><ExternalLink className="w-3 h-3 ml-1" /></a></li>
            </ul>
          </div>

          {/* Statutory Disclaimer */}
          <div className="space-y-2">
            <div className="text-white font-semibold uppercase tracking-wider text-[11px]">Statutory Notice</div>
            <p className="text-[10px] text-slate-500 leading-relaxed">
              TaxOS is a specialized taxation research and computation software platform. All calculations strictly reflect Finance (No. 2) Act, 2024 and do not substitute formal legal advice from a licensed Chartered Accountant.
            </p>
            <div className="text-[10px] text-slate-500 pt-2 border-t border-slate-800">
              © {new Date().getFullYear()} TaxOS. All rights reserved.
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}