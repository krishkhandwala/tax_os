"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Bot,
  Calculator,
  CreditCard,
  TrendingUp,
  Cpu,
  Sparkles,
  Briefcase,
  Network,
  ChevronDown,
  ChevronRight,
  FileCheck2
} from "lucide-react";

export default function Sidebar() {
  const pathname = usePathname();
  const [showLab, setShowLab] = useState(false);

  const isCurrent = (href: string) => {
    if (href === "/dashboard") return pathname === "/dashboard";
    return pathname.startsWith(href);
  };

  const caWorkbenchSuites = [
    {
      label: "CA Client Workbench",
      href: "/finance",
      icon: Briefcase,
      badge: "Excel + 2B",
      description: "2B, MSME 43B(h) & TDS Audits"
    },
    {
      label: "Executive Dashboard",
      href: "/dashboard",
      icon: LayoutDashboard,
      badge: "Overview",
      description: "Client Tax Position & Risk"
    },
    {
      label: "Tax Calculator (115BAC)",
      href: "/computation",
      icon: Calculator,
      badge: "FA 2024",
      description: "Old vs New Regime Savings"
    },
    {
      label: "Notice & Law Research",
      href: "/analyst",
      icon: Bot,
      badge: "Citations",
      description: "Bare Act & SC Case Law"
    },
    {
      label: "Ledger TDS Classifier",
      href: "/transactions",
      icon: CreditCard,
      badge: "194C / J",
      description: "Flag Missing TDS & S.37"
    },
    {
      label: "What-If Simulator",
      href: "/simulations",
      icon: TrendingUp,
      badge: "CapEx",
      description: "S.32 Depreciation & Regimes"
    },
    {
      label: "Tax Audit & Form 3CD",
      href: "/audit",
      icon: FileCheck2,
      badge: "25 Rules",
      description: "44AB & Disallowance Checklist"
    }
  ];

  const aiLabTools = [
    { label: "AI Knowledge Graph", href: "/ai-graph", icon: Network, tag: "KùzuDB" },
    { label: "Graph-SelfRAG Engine", href: "/graph-rag", icon: TrendingUp, tag: "HippoRAG" },
    { label: "Model Training Center", href: "/model-training", icon: Sparkles, tag: "Qwen2.5" },
    { label: "Digital Twin DAG", href: "/digital-twin", icon: Cpu, tag: "0.14ms" }
  ];

  return (
    <aside className="w-64 bg-[#1C1E5D] text-white flex flex-col h-screen select-none shrink-0 z-30 border-r border-[#2E2D8E]/60 shadow-xl">
      {/* Brand Header */}
      <div className="h-16 px-5 bg-[#141544] flex items-center justify-between border-b border-[#2E2D8E]/50">
        <Link href="/finance" className="flex items-center space-x-3 group">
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
                CA PRO
              </span>
            </div>
            <p className="text-[10px] text-slate-300 font-medium">CA Firm Practice Suite</p>
          </div>
        </Link>
      </div>

      {/* Navigation Scroll Area */}
      <nav className="flex-1 overflow-y-auto px-3.5 py-4 space-y-1.5 text-xs" aria-label="TaxOS Main Navigation">
        <div className="text-[10px] font-mono uppercase text-slate-400 px-3 py-1 font-bold tracking-wider">
          CA Firm Workflows
        </div>

        {caWorkbenchSuites.map((item, idx) => {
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

        {/* Collapsible AI Engine & Lab (Tucked away so CA daily flow stays clean) */}
        <div className="pt-4 pb-1">
          <div className="border-t border-[#2E2D8E]/50 my-1"></div>
          <button
            onClick={() => setShowLab(!showLab)}
            className="w-full flex items-center justify-between text-[10px] font-mono uppercase text-slate-400 hover:text-white px-3 py-1.5 font-bold tracking-wider transition"
          >
            <span>AI Engine &amp; Lab (Admin)</span>
            {showLab ? <ChevronDown className="w-3.5 h-3.5" /> : <ChevronRight className="w-3.5 h-3.5" />}
          </button>
        </div>

        {showLab && aiLabTools.map((tool, idx) => {
          const Icon = tool.icon;
          return (
            <Link
              key={idx}
              href={tool.href}
              className={`flex items-center justify-between px-3 py-2 rounded-lg font-medium transition ${
                isCurrent(tool.href) ? "bg-[#2E2D8E] text-white" : "text-slate-300 hover:bg-[#2E2D8E]/30"
              }`}
            >
              <div className="flex items-center space-x-2.5">
                <Icon className="w-3.5 h-3.5 text-slate-400" />
                <span>{tool.label}</span>
              </div>
              <span className="text-[9px] font-mono text-slate-400">{tool.tag}</span>
            </Link>
          );
        })}
      </nav>

      {/* Footer Quick Export Tip */}
      <div className="p-3.5 bg-[#141544] border-t border-[#2E2D8E]/50 text-xs">
        <div className="bg-[#1C1E5D] p-2.5 rounded-xl border border-[#2E2D8E] flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Briefcase className="w-4 h-4 text-accent" />
            <div>
              <span className="text-[11px] font-bold text-white block">Excel Working Papers</span>
              <span className="text-[9px] text-slate-400">Upload .xlsx / 2B .json</span>
            </div>
          </div>
          <Link href="/finance" className="text-accent hover:underline text-xs font-bold">
            Open
          </Link>
        </div>
      </div>
    </aside>
  );
}
