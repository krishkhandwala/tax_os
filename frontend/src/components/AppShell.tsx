"use client";

import React from "react";
import { usePathname } from "next/navigation";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { AlertCircle, ShieldAlert } from "lucide-react";

export default function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const isLandingPage = pathname === "/";

  if (isLandingPage) {
    return <div className="min-h-screen bg-[#070E1E] text-slate-100">{children}</div>;
  }

  return (
    <div className="flex flex-col h-screen overflow-hidden bg-[#070E1E] text-slate-100">
      {/* Balaka-style Demo Mode / Statutory Framework Banner */}
      <div className="bg-amber-500 text-amber-950 py-1.5 px-4 text-xs font-bold tracking-wide flex items-center justify-center space-x-2 shrink-0 z-40 shadow-sm">
        <span className="inline-block w-2 h-2 rounded-full bg-amber-900 animate-ping"></span>
        <span>
          ACTIVE WORKSPACE: Assessment Year (AY) 2025-26 • Governed by Finance (No. 2) Act, 2024 • Section 115BAC & GSTR-2B Sec 16(2)(aa)
        </span>
      </div>

      <div className="flex flex-1 min-h-0 overflow-hidden">
        {/* Balaka Royal Indigo Sidebar */}
        <Sidebar />

        {/* Content Shell */}
        <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
          <Header />
          <main className="flex-1 overflow-y-auto p-6 bg-slate-950/60">
            {children}
          </main>
        </div>
      </div>
    </div>
  );
}