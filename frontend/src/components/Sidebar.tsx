"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Bot,
  Calculator,
  Receipt,
  CreditCard,
  TrendingUp,
  Cpu,
  Sparkles,
  ChevronRight,
  Briefcase,
  Network
} from "lucide-react";

export default function Sidebar() {
  const pathname = usePathname();

  const isCurrent = (href: string) => {
    if (href === "/dashboard") return pathname === "/dashboard";
    return pathname.startsWith(href);
  };

  const coreSuites = [
    {
      label: "Executive Dashboard",
      href: "/dashboard",
      icon: LayoutDashboard,
      badge: "Core",
      description: "Twin State & Live Tax Position"
    },
    {
      label: "Finance Command Center",
      href: "/finance",
      icon: Briefcase,
      badge: "Recons",
      description: "2B, 26AS & 43B(h) MSME Audits"
    },
    {
      label: "AI Tax Analyst",
      href: "/analyst",
      icon: Bot,
      badge: "Self-RAG",
      description: "Bare Act Citations & Opinions"
    },
    {
      label: "Tax Calculator (115BAC)",
      href: "/computation",
      icon: Calculator,
      badge: "FA 2024",
      description: "Old vs New Regime Savings"
    },
    {
      label: "Transaction Classifier",
      href: "/transactions",
      icon: CreditCard,
      badge: "TDS / ITC",
      description: "Auto-detect S.37, 194J, 194-I"
    },
    {
      label: "GST & 2B Reconciler",
      href: "/gst",
      icon: Receipt,
      badge: "S.16(2)(aa)",
      description: "Catch Missing Supplier Invoices"
    },
    {
      label: "What-If Simulator",
      href: "/simulations",
      icon: TrendingUp,
      badge: "Decision",
      description: "CapEx & Regime Optimization"
    }
  ];

  return (
    <aside className="w-64 bg-[#1C1E5D] text-white flex flex-col h-screen select-none shrink-0 z-30 border-r border-[#2E2D8E]/60 shadow-xl">
      {/* Brand Header */}
      <div className="h-16 px-5 bg-[#141544] flex items-center justify-between border-b border-[#2E2D8E]/50">
        <Link href="/dashboard" className="flex items-center space-x-3 group">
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
            <p className="text-[10px] text-slate-300 font-medium">India Tax Intelligence Platform</p>
          </div>
        </Link>
      </div>

      {/* Navigation Scroll Area */}
      <nav className="flex-1 overflow-y-auto px-3.5 py-4 space-y-1.5 text-xs" aria-label="TaxOS Main Navigation">
        <div className="text-[10px] font-mono uppercase text-slate-400 px-3 py-1 font-bold tracking-wider">
          Core Commercial Suites
        </div>

        {coreSuites.map((item, idx) => {
          const Icon = item.icon;
          const active = isCurrent(item.href);
          return (
            <Link
              key={idx}
              href={item.href}
              className={`flex items-center justify-between px-3 py-2.5 rounded-xl font-medium transition-all ${
                active
                  ? "bg-[#2E2D8E] text-white shadow-md font-semibold ring-1 ring-accent/30"
                  : "text-slate-200 hover:bg-[#2E2D8E]/40 hover:text-white"
              }`}
            >
              <div className="flex items-center space-x-3 truncate">
                <Icon className={`w-4 h-4 shrink-0 ${active ? "text-accent" : "text-slate-300"}`} />
                <div>
                  <div className="truncate text-xs font-semibold">{item.label}</div>
                  <div className="text-[10px] text-slate-400 truncate">{item.description}</div>
                </div>
              </div>
              {item.badge && (
                <span className="text-[9px] bg-accent/15 text-accent px-1.5 py-0.5 rounded font-mono font-bold shrink-0 ml-1">
                  {item.badge}
                </span>
              )}
            </Link>
          );
        })}

        {/* Separator */}
        <div className="pt-4 pb-1">
          <div className="border-t border-[#2E2D8E]/50 my-1"></div>
          <div className="text-[10px] font-mono uppercase text-slate-400 px-3 py-1 font-bold tracking-wider">
            Deep Research & Compliance
          </div>
        </div>

        <Link
          href="/ai-graph"
          className={`flex items-center justify-between px-3 py-2 rounded-lg font-medium transition ${
            isCurrent("/ai-graph") ? "bg-[#2E2D8E] text-white" : "text-slate-300 hover:bg-[#2E2D8E]/30"
          }`}
        >
          <div className="flex items-center space-x-2.5">
            <Network className="w-3.5 h-3.5 text-accent" />
            <span>AI Knowledge Graph</span>
          </div>
          <span className="text-[9px] bg-purple-500/20 text-purple-300 px-1.5 py-0.5 rounded font-mono font-bold">Interactive</span>
        </Link>

        <Link
          href="/graph-rag"
          className={`flex items-center justify-between px-3 py-2 rounded-lg font-medium transition ${
            isCurrent("/graph-rag") ? "bg-[#2E2D8E] text-white" : "text-slate-300 hover:bg-[#2E2D8E]/30"
          }`}
        >
          <div className="flex items-center space-x-2.5">
            <TrendingUp className="w-3.5 h-3.5 text-accent" />
            <span>GraphRAG & Self-RAG</span>
          </div>
          <span className="text-[9px] bg-accent/20 text-accent px-1.5 py-0.5 rounded font-mono font-bold">Multi-Hop</span>
        </Link>

        <Link
          href="/model-training"
          className={`flex items-center justify-between px-3 py-2 rounded-lg font-medium transition ${
            isCurrent("/model-training") ? "bg-[#2E2D8E] text-white" : "text-slate-300 hover:bg-[#2E2D8E]/30"
          }`}
        >
          <div className="flex items-center space-x-2.5">
            <Sparkles className="w-3.5 h-3.5 text-accent" />
            <span>Model Training & Datasets</span>
          </div>
          <span className="text-[9px] bg-accent/20 text-accent px-1.5 py-0.5 rounded font-mono font-bold">Qwen2.5</span>
        </Link>

        <Link
          href="/digital-twin"
          className={`flex items-center justify-between px-3 py-2 rounded-lg font-medium transition ${
            isCurrent("/digital-twin") ? "bg-[#2E2D8E] text-white" : "text-slate-300 hover:bg-[#2E2D8E]/30"
          }`}
        >
          <div className="flex items-center space-x-2.5">
            <Cpu className="w-3.5 h-3.5 text-slate-400" />
            <span>Digital Twin DAG View</span>
          </div>
          <span className="text-[9px] font-mono text-slate-400">0.55ms</span>
        </Link>

        <Link
          href="/audit"
          className={`flex items-center justify-between px-3 py-2 rounded-lg font-medium transition ${
            isCurrent("/audit") ? "bg-[#2E2D8E] text-white" : "text-slate-300 hover:bg-[#2E2D8E]/30"
          }`}
        >
          <div className="flex items-center space-x-2.5">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-400"></span>
            <span>Tax Audit & Form 3CD</span>
          </div>
          <span className="text-[9px] font-mono text-slate-400">25 Rules</span>
        </Link>
      </nav>

      {/* Footer Info & Demo Scenario Tag */}
      <div className="p-3.5 bg-[#141544] border-t border-[#2E2D8E]/50 text-xs">
        <div className="bg-[#1C1E5D] p-2.5 rounded-xl border border-[#2E2D8E] flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Sparkles className="w-4 h-4 text-accent" />
            <div>
              <span className="text-[11px] font-bold text-white block">Ready to Demo</span>
              <span className="text-[9px] text-slate-400">4 Pre-loaded Test Datasets</span>
            </div>
          </div>
          <Link href="/dashboard" className="text-accent hover:underline text-xs font-bold">
            Test
          </Link>
        </div>
      </div>
    </aside>
  );
}
