"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Briefcase,
  GitMerge,
  Network,
  Calculator
} from "lucide-react";

export default function Sidebar() {
  const pathname = usePathname();

  const isCurrent = (href: string) => {
    return pathname.startsWith(href);
  };

  const coreFeatures = [
    {
      label: "CA Excel & 2B Workbench",
      href: "/finance",
      icon: Briefcase,
      badge: "Excel + AI",
      description: "2B, MSME 43B(h) & TDS Audit"
    },
    {
      label: "Graph-SelfRAG Reasoner",
      href: "/graph-rag",
      icon: GitMerge,
      badge: "Self-RAG",
      description: "Multi-Hop Law & Precedents"
    },
    {
      label: "AI Knowledge Graph",
      href: "/ai-graph",
      icon: Network,
      badge: "Graph DB",
      description: "KùzuDB, HydraDB & Cypher"
    },
    {
      label: "Tax Calculator (FA 2024)",
      href: "/computation",
      icon: Calculator,
      badge: "115BAC",
      description: "Old vs New Regime & 112A"
    }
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
                AI
              </span>
            </div>
            <p className="text-[10px] text-slate-300 font-medium">Graph-Grounded CA Intelligence</p>
          </div>
        </Link>
      </div>

      {/* Focused 4-Feature Navigation */}
      <nav className="flex-1 overflow-y-auto px-3.5 py-5 space-y-2 text-xs" aria-label="TaxOS Core Navigation">
        <div className="text-[10px] font-mono uppercase text-slate-400 px-3 py-1 font-bold tracking-wider">
          Core Product
        </div>

        {coreFeatures.map((item, idx) => {
          const Icon = item.icon;
          const active = isCurrent(item.href);
          return (
            <Link
              key={idx}
              href={item.href}
              className={`flex items-center justify-between px-3 py-3 rounded-xl font-medium transition-all ${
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
              <span className="text-[9px] bg-accent/15 text-accent px-1.5 py-0.5 rounded font-mono font-bold shrink-0 ml-1">
                {item.badge}
              </span>
            </Link>
          );
        })}
      </nav>

      {/* Clean Footer */}
      <div className="p-3.5 bg-[#141544] border-t border-[#2E2D8E]/50 text-xs">
        <div className="bg-[#1C1E5D] p-3 rounded-xl border border-[#2E2D8E] space-y-1">
          <div className="text-[11px] font-bold text-white">Dual-Graph + Self-RAG</div>
          <div className="text-[10px] text-slate-400">KùzuDB • HydraDB • Qwen2.5</div>
        </div>
      </div>
    </aside>
  );
}
