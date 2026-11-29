"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Bot,
  Scale,
  Calculator,
  Receipt,
  FileText,
  CalendarCheck2,
  ShieldAlert,
  GitCompare,
  FileSpreadsheet,
  Building2,
  ChevronDown,
  Sparkles,
  Home,
  CheckCircle2,
  FileCheck2,
  ShieldCheck,
  FolderTree
} from "lucide-react";

export default function Sidebar() {
  const pathname = usePathname();

  const isCurrent = (href: string) => {
    if (href === "/dashboard") return pathname === "/dashboard";
    return pathname.startsWith(href);
  };

  return (
    <aside className="w-64 bg-[#1C1E5D] text-white flex flex-col h-screen select-none shrink-0 z-30 border-r border-[#2E2D8E]/60 shadow-xl">
      {/* Brand Header with Balaka-style Logo */}
      <div className="h-16 px-4 bg-[#141544] flex items-center justify-between border-b border-[#2E2D8E]/50">
        <Link href="/dashboard" className="flex items-center space-x-3 group">
          {/* Stylized B-Mark / TaxOS Emblem */}
          <div className="w-9 h-9 rounded-xl bg-[#2E2D8E] border border-accent/40 flex items-center justify-center shadow-md group-hover:scale-105 transition-transform">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M4 4H13C16.3137 4 19 6.68629 19 10C19 11.8487 18.1636 13.5022 16.8406 14.6054C18.1636 15.7086 19 17.3621 19 19.2108C19 20.7512 17.7512 22 16.2108 22H4V4Z" stroke="#58C034" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
              <path d="M4 12H14" stroke="#FFFFFF" strokeWidth="2.5" strokeLinecap="round"/>
            </svg>
          </div>
          <div>
            <div className="flex items-center space-x-1.5">
              <span className="text-white font-bold tracking-tight text-lg">Tax<span className="text-accent">OS</span></span>
              <span className="text-[9px] bg-accent/20 border border-accent/40 text-accent px-1.5 py-0.2 rounded font-mono font-bold">
                PRO
              </span>
            </div>
            <p className="text-[10px] text-slate-300 font-medium">Indian Tax Intelligence Platform</p>
          </div>
        </Link>
      </div>

      {/* Navigation Scroll Area */}
      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-2 text-sm" aria-label="TaxOS Main Navigation">
        {/* Standalone Dashboard Link */}
        <Link
          href="/dashboard"
          className={`flex items-center justify-between px-3 py-2 rounded-lg text-xs font-semibold transition-colors ${
            isCurrent("/dashboard")
              ? "bg-[#2E2D8E] text-white shadow"
              : "text-slate-200 hover:bg-[#2E2D8E]/50 hover:text-white"
          }`}
        >
          <div className="flex items-center space-x-2.5">
            <LayoutDashboard className="w-4 h-4 text-accent" />
            <span>Executive Overview</span>
          </div>
        </Link>

        {/* Group 1: Direct Tax & Income Tax */}
        <details className="space-y-1" open>
          <summary className="flex items-center justify-between w-full px-3 py-2 rounded-lg text-slate-200 hover:bg-[#2E2D8E]/40 hover:text-white transition-colors text-xs font-bold cursor-pointer">
            <span className="flex items-center space-x-2.5">
              <Calculator className="w-4 h-4 text-accent" />
              <span>Direct Tax & Income Tax</span>
            </span>
            <ChevronDown className="w-3.5 h-3.5 chevron text-slate-400" />
          </summary>
          <div className="pl-4 space-y-0.5 pt-1">
            <Link
              href="/computation"
              className={`flex items-center justify-between px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                isCurrent("/computation")
                  ? "bg-[#2E2D8E] text-accent font-semibold"
                  : "text-slate-300 hover:bg-[#2E2D8E]/30 hover:text-white"
              }`}
            >
              <span>Section 115BAC Computation</span>
              <span className="text-[9px] bg-accent/20 text-accent px-1 py-0.2 rounded font-mono font-bold">FA 2024</span>
            </Link>
            <Link
              href="/analyst"
              className={`flex items-center justify-between px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                isCurrent("/analyst")
                  ? "bg-[#2E2D8E] text-accent font-semibold"
                  : "text-slate-300 hover:bg-[#2E2D8E]/30 hover:text-white"
              }`}
            >
              <span>AI Tax Research Analyst</span>
              <span className="text-[9px] bg-indigo-500/30 text-indigo-200 px-1 py-0.2 rounded font-mono">RAG</span>
            </Link>
            <Link
              href="/research"
              className={`flex items-center px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                isCurrent("/research")
                  ? "bg-[#2E2D8E] text-accent font-semibold"
                  : "text-slate-300 hover:bg-[#2E2D8E]/30 hover:text-white"
              }`}
            >
              <span>Statutory Law Search</span>
            </Link>
          </div>
        </details>

        {/* Group 2: GST & Indirect Tax Intelligence */}
        <details className="space-y-1" open>
          <summary className="flex items-center justify-between w-full px-3 py-2 rounded-lg text-slate-200 hover:bg-[#2E2D8E]/40 hover:text-white transition-colors text-xs font-bold cursor-pointer">
            <span className="flex items-center space-x-2.5">
              <Receipt className="w-4 h-4 text-accent" />
              <span>GST & Indirect Tax</span>
            </span>
            <ChevronDown className="w-3.5 h-3.5 chevron text-slate-400" />
          </summary>
          <div className="pl-4 space-y-0.5 pt-1">
            <Link
              href="/gst"
              className={`flex items-center justify-between px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                isCurrent("/gst")
                  ? "bg-[#2E2D8E] text-accent font-semibold"
                  : "text-slate-300 hover:bg-[#2E2D8E]/30 hover:text-white"
              }`}
            >
              <span>GSTR-2B vs Books Recon</span>
              <span className="text-[9px] bg-blue-500/20 text-blue-300 px-1 py-0.2 rounded font-mono">Sec 16(2)</span>
            </Link>
          </div>
        </details>

        {/* Group 3: Document Intelligence & TDS */}
        <details className="space-y-1" open>
          <summary className="flex items-center justify-between w-full px-3 py-2 rounded-lg text-slate-200 hover:bg-[#2E2D8E]/40 hover:text-white transition-colors text-xs font-bold cursor-pointer">
            <span className="flex items-center space-x-2.5">
              <FileText className="w-4 h-4 text-accent" />
              <span>Document Intelligence & TDS</span>
            </span>
            <ChevronDown className="w-3.5 h-3.5 chevron text-slate-400" />
          </summary>
          <div className="pl-4 space-y-0.5 pt-1">
            <Link
              href="/documents"
              className={`flex items-center justify-between px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                isCurrent("/documents")
                  ? "bg-[#2E2D8E] text-accent font-semibold"
                  : "text-slate-300 hover:bg-[#2E2D8E]/30 hover:text-white"
              }`}
            >
              <span>AIS / 26AS Validation Matrix</span>
              <span className="text-[9px] bg-slate-800 text-slate-300 px-1 py-0.2 rounded font-mono">OCR</span>
            </Link>
          </div>
        </details>

        {/* Group 4: Tax Audit Room & Compliance */}
        <details className="space-y-1" open>
          <summary className="flex items-center justify-between w-full px-3 py-2 rounded-lg text-slate-200 hover:bg-[#2E2D8E]/40 hover:text-white transition-colors text-xs font-bold cursor-pointer">
            <span className="flex items-center space-x-2.5">
              <ShieldAlert className="w-4 h-4 text-accent" />
              <span>Tax Audit & Risk Room</span>
            </span>
            <ChevronDown className="w-3.5 h-3.5 chevron text-slate-400" />
          </summary>
          <div className="pl-4 space-y-0.5 pt-1">
            <Link
              href="/audit"
              className={`flex items-center justify-between px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                isCurrent("/audit")
                  ? "bg-[#2E2D8E] text-accent font-semibold"
                  : "text-slate-300 hover:bg-[#2E2D8E]/30 hover:text-white"
              }`}
            >
              <span>Automated Audit (25+ Rules)</span>
              <span className="text-[9px] bg-rose-500/20 text-rose-300 px-1 py-0.2 rounded font-mono font-bold">269SS/T</span>
            </Link>
            <Link
              href="/compliance"
              className={`flex items-center px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                isCurrent("/compliance")
                  ? "bg-[#2E2D8E] text-accent font-semibold"
                  : "text-slate-300 hover:bg-[#2E2D8E]/30 hover:text-white"
              }`}
            >
              <span>Compliance Calendar</span>
            </Link>
          </div>
        </details>

        {/* Group 5: Amendments & Reports */}
        <details className="space-y-1" open>
          <summary className="flex items-center justify-between w-full px-3 py-2 rounded-lg text-slate-200 hover:bg-[#2E2D8E]/40 hover:text-white transition-colors text-xs font-bold cursor-pointer">
            <span className="flex items-center space-x-2.5">
              <FileSpreadsheet className="w-4 h-4 text-accent" />
              <span>Amendments & Reports</span>
            </span>
            <ChevronDown className="w-3.5 h-3.5 chevron text-slate-400" />
          </summary>
          <div className="pl-4 space-y-0.5 pt-1">
            <Link
              href="/amendments"
              className={`flex items-center px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                isCurrent("/amendments")
                  ? "bg-[#2E2D8E] text-accent font-semibold"
                  : "text-slate-300 hover:bg-[#2E2D8E]/30 hover:text-white"
              }`}
            >
              <span>Legislative Amendments</span>
            </Link>
            <Link
              href="/reports"
              className={`flex items-center px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                isCurrent("/reports")
                  ? "bg-[#2E2D8E] text-accent font-semibold"
                  : "text-slate-300 hover:bg-[#2E2D8E]/30 hover:text-white"
              }`}
            >
              <span>Audit Pack & Reports</span>
            </Link>
          </div>
        </details>

        {/* Quick Link back to Website / Landing Page */}
        <div className="pt-2">
          <Link
            href="/"
            className="flex items-center justify-between px-3 py-2 rounded-lg text-xs font-medium text-slate-300 hover:bg-[#2E2D8E]/40 hover:text-white transition-colors border border-[#2E2D8E]/40"
          >
            <div className="flex items-center space-x-2">
              <Home className="w-3.5 h-3.5 text-accent" />
              <span>TaxOS Public Portal</span>
            </div>
            <span className="text-[10px] text-slate-400">Home ↗</span>
          </Link>
        </div>
      </nav>

      {/* Active Organization & Engine Status (Balaka footer card) */}
      <div className="p-3 bg-[#141544] border-t border-[#2E2D8E]/50">
        <div className="bg-[#1C1E5D] p-2.5 rounded-lg border border-[#2E2D8E]">
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-[11px] font-semibold text-slate-100 truncate flex items-center space-x-1.5">
              <Building2 className="w-3.5 h-3.5 text-accent shrink-0" />
              <span className="truncate">Sharma & Associates</span>
            </span>
            <span className="text-[9px] bg-accent/20 text-accent border border-accent/40 px-1 py-0.2 rounded font-mono font-bold">FCA</span>
          </div>
          <div className="flex items-center justify-between text-[10px] text-slate-300 pt-1 border-t border-[#2E2D8E]/60 font-mono">
            <span className="flex items-center space-x-1">
              <span className="w-1.5 h-1.5 rounded-full bg-accent inline-block animate-pulse"></span>
              <span>ITA 1961/2025</span>
            </span>
            <span>AY 2025-26</span>
          </div>
        </div>
      </div>
    </aside>
  );
}