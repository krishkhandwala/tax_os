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
  CreditCard,
  Cpu,
  TrendingUp,
  Settings,
  BookOpen
} from "lucide-react";

export default function Sidebar() {
  const pathname = usePathname();

  const isCurrent = (href: string) => {
    if (href === "/dashboard") return pathname === "/dashboard";
    return pathname.startsWith(href);
  };

  const navItems = [
    { label: "1. Overview", href: "/dashboard", icon: LayoutDashboard },
    { label: "2. AI Tax Analyst", href: "/analyst", icon: Bot, badge: "Self-RAG" },
    { label: "3. Tax Law Research", href: "/research", icon: Scale },
    { label: "4. Digital Twin", href: "/digital-twin", icon: Cpu, badge: "Adaptive" },
    { label: "5. Transactions", href: "/transactions", icon: CreditCard },
    { label: "6. Income Tax (115BAC)", href: "/computation", icon: Calculator },
    { label: "7. GST Intelligence", href: "/gst", icon: Receipt },
    { label: "8. Document AI", href: "/documents", icon: FileText },
    { label: "9. Compliance Centre", href: "/compliance", icon: CalendarCheck2 },
    { label: "10. Tax Audit (Form 3CD)", href: "/audit", icon: ShieldAlert },
    { label: "11. Amendment Tracker", href: "/amendments", icon: GitCompare },
    { label: "12. Scenario Simulator", href: "/simulations", icon: TrendingUp, badge: "What-If" },
    { label: "13. Statutory Reports", href: "/reports", icon: FileSpreadsheet },
    { label: "14. Knowledge Base", href: "/research", icon: BookOpen }
  ];

  return (
    <aside className="w-64 bg-[#1C1E5D] text-white flex flex-col h-screen select-none shrink-0 z-30 border-r border-[#2E2D8E]/60 shadow-xl">
      {/* Brand Header */}
      <div className="h-14 px-4 bg-[#141544] flex items-center justify-between border-b border-[#2E2D8E]/50">
        <Link href="/dashboard" className="flex items-center space-x-3 group">
          <div className="w-8 h-8 rounded-xl bg-[#2E2D8E] border border-accent/40 flex items-center justify-center shadow-md group-hover:scale-105 transition-transform">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M4 4H13C16.3137 4 19 6.68629 19 10C19 11.8487 18.1636 13.5022 16.8406 14.6054C18.1636 15.7086 19 17.3621 19 19.2108C19 20.7512 17.7512 22 16.2108 22H4V4Z" stroke="#58C034" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
              <path d="M4 12H14" stroke="#FFFFFF" strokeWidth="2.5" strokeLinecap="round"/>
            </svg>
          </div>
          <div>
            <div className="flex items-center space-x-1.5">
              <span className="text-white font-bold tracking-tight text-base">Tax<span className="text-accent">OS</span></span>
              <span className="text-[9px] bg-accent/20 border border-accent/40 text-accent px-1 py-0.2 rounded font-mono font-bold">
                ENTERPRISE
              </span>
            </div>
            <p className="text-[9px] text-slate-300 font-medium">India Tax Intelligence Platform</p>
          </div>
        </Link>
      </div>

      {/* Navigation Scroll Area */}
      <nav className="flex-1 overflow-y-auto px-3 py-3 space-y-1 text-xs" aria-label="TaxOS Main Navigation">
        <div className="text-[10px] font-mono uppercase text-slate-400 px-3 py-1 font-semibold tracking-wider">
          Enterprise Workspaces
        </div>

        {navItems.map((item, idx) => {
          const Icon = item.icon;
          const active = isCurrent(item.href);
          return (
            <Link
              key={idx}
              href={item.href}
              className={`flex items-center justify-between px-3 py-2 rounded-lg font-medium transition-colors ${
                active
                  ? "bg-[#2E2D8E] text-white shadow font-semibold"
                  : "text-slate-200 hover:bg-[#2E2D8E]/40 hover:text-white"
              }`}
            >
              <div className="flex items-center space-x-2.5 truncate">
                <Icon className={`w-4 h-4 shrink-0 ${active ? "text-accent" : "text-slate-400"}`} />
                <span className="truncate">{item.label}</span>
              </div>
              {item.badge && (
                <span className="text-[9px] bg-accent/20 text-accent px-1.5 py-0.2 rounded font-mono font-bold shrink-0 ml-1">
                  {item.badge}
                </span>
              )}
            </Link>
          );
        })}
      </nav>

      {/* Footer Info */}
      <div className="p-3 bg-[#141544] border-t border-[#2E2D8E]/50 text-[10px] text-slate-400">
        <div className="flex items-center justify-between font-mono">
          <span>Engine: FA 2024</span>
          <span className="text-emerald-400 font-bold">v2.4.0 Online</span>
        </div>
      </div>
    </aside>
  );
}
