"use client";

import React, { useState } from "react";
import Link from "next/link";
import {
  Bell,
  Search,
  CheckCircle2,
  Calendar,
  Building,
  ChevronDown,
  User,
  ShieldCheck,
  AlertTriangle,
  Briefcase,
  Users,
  Sparkles
} from "lucide-react";

export default function Header() {
  const [selectedFY, setSelectedFY] = useState("2024-25");
  const [showNotifications, setShowNotifications] = useState(false);
  const [showWorkspaceMenu, setShowWorkspaceMenu] = useState(false);
  const [currentWorkspace, setCurrentWorkspace] = useState("BUSINESS");

  const workspaces = [
    {
      id: "BUSINESS",
      name: "Sharma & Associates LLP",
      category: "Business Workspace",
      pan: "AAACT1234D",
      gstin: "27AAACT1234D1Z5",
      type: "FIRM / PGBP"
    },
    {
      id: "INDIVIDUAL",
      name: "Rajesh Sharma (Individual Assessee)",
      category: "Individual Taxpayer Workspace",
      pan: "AAAPS9920F",
      gstin: "N/A",
      type: "Salary & Capital Gains"
    },
    {
      id: "CA_FIRM",
      name: "Sharma & Partners, Chartered Accountants",
      category: "CA Firm & Tax Professional Practice",
      pan: "AAACF8831A",
      gstin: "27AAACF8831A1Z8",
      type: "Multi-Client Practice (42 Clients)"
    }
  ];

  const activeWs = workspaces.find((w) => w.id === currentWorkspace) || workspaces[0];

  return (
    <header className="h-14 bg-slate-900 border-b border-slate-800 flex items-center justify-between px-6 shrink-0 z-20">
      {/* Search Input */}
      <div className="flex items-center space-x-3 w-80">
        <div className="relative w-full">
          <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Search sections (112A, 115BAC), audit rules, GSTIN..."
            className="w-full bg-slate-800 border border-slate-700/80 rounded-md pl-9 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-accent transition-colors"
          />
        </div>
      </div>

      {/* Control Strip */}
      <div className="flex items-center space-x-4">
        {/* Workspace Switcher */}
        <div className="relative">
          <button
            onClick={() => setShowWorkspaceMenu(!showWorkspaceMenu)}
            className="flex items-center space-x-2 bg-slate-800 hover:bg-slate-700 border border-slate-700 px-3 py-1.5 rounded-lg text-xs text-slate-200 transition"
          >
            <Briefcase className="w-3.5 h-3.5 text-accent" />
            <div className="text-left">
              <span className="font-semibold block leading-tight">{activeWs.name}</span>
              <span className="text-[10px] text-slate-400 block">{activeWs.category}</span>
            </div>
            <ChevronDown className="w-3 h-3 text-slate-400 ml-1" />
          </button>

          {showWorkspaceMenu && (
            <div className="absolute right-0 mt-2 w-80 bg-slate-900 border border-slate-700 rounded-xl shadow-2xl py-2 z-50">
              <div className="px-3 py-1.5 border-b border-slate-800 text-[10px] font-mono uppercase text-slate-400">
                Switch Target Tax Workspace
              </div>
              <div className="p-1 space-y-1">
                {workspaces.map((ws) => (
                  <button
                    key={ws.id}
                    onClick={() => {
                      setCurrentWorkspace(ws.id);
                      setShowWorkspaceMenu(false);
                    }}
                    className={`w-full text-left p-2.5 rounded-lg transition text-xs ${
                      currentWorkspace === ws.id
                        ? "bg-[#1C1E5D] text-white border border-[#2E2D8E]"
                        : "text-slate-300 hover:bg-slate-800"
                    }`}
                  >
                    <div className="font-bold flex items-center justify-between">
                      <span>{ws.name}</span>
                      {currentWorkspace === ws.id && <span className="text-[10px] text-accent font-bold">ACTIVE</span>}
                    </div>
                    <div className="text-[10px] text-slate-400 mt-0.5">{ws.category}</div>
                    <div className="flex items-center space-x-2 mt-1.5 text-[10px] font-mono text-slate-400">
                      <span className="bg-slate-800 px-1.5 py-0.2 rounded">PAN: {ws.pan}</span>
                      <span className="bg-slate-800 px-1.5 py-0.2 rounded">{ws.type}</span>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Rules Engine Status Badge */}
        <div className="hidden lg:flex items-center space-x-1.5 bg-[#1C1E5D] border border-[#2E2D8E] px-2.5 py-1 rounded-md text-[11px] font-mono text-slate-200">
          <ShieldCheck className="w-3.5 h-3.5 text-accent" />
          <span>Tax Engine:</span>
          <span className="text-accent font-semibold">FA 2024 No.2 Active</span>
        </div>

        {/* Financial Year Selector */}
        <div className="flex items-center space-x-2 bg-slate-800 border border-slate-700 px-2.5 py-1 rounded-md text-xs">
          <Calendar className="w-3.5 h-3.5 text-accent" />
          <span className="text-slate-400 font-medium">Period:</span>
          <select
            value={selectedFY}
            onChange={(e) => setSelectedFY(e.target.value)}
            className="bg-transparent text-slate-200 font-medium text-xs focus:outline-none cursor-pointer"
          >
            <option value="2024-25" className="bg-slate-900 text-slate-200">
              FY 2024-25 (AY 2025-26)
            </option>
            <option value="2025-26" className="bg-slate-900 text-slate-200">
              FY 2025-26 (AY 2026-27)
            </option>
          </select>
        </div>

        {/* Notifications */}
        <div className="relative">
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            className="p-1.5 rounded-md hover:bg-slate-800 text-slate-300 hover:text-white relative transition-colors"
            title="Compliance Alerts"
          >
            <Bell className="w-4 h-4" />
            <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-accent ring-2 ring-slate-900"></span>
          </button>

          {showNotifications && (
            <div className="absolute right-0 mt-2 w-80 bg-slate-900 border border-slate-800 rounded-lg shadow-xl py-2 z-50">
              <div className="px-3 py-2 border-b border-slate-800 flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-200">Compliance Alerts</span>
                <span className="text-[10px] bg-slate-800 text-slate-400 px-1.5 py-0.5 rounded font-mono">2 Active</span>
              </div>
              <div className="p-2 space-y-2">
                <div className="p-2 rounded bg-slate-800/60 border border-slate-700/60 text-xs">
                  <div className="flex items-center space-x-1.5 text-accent font-medium mb-1">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    <span>Advance Tax Q3 Verified</span>
                  </div>
                  <p className="text-[11px] text-slate-400">75% cumulative installment deposited within statutory deadline.</p>
                </div>
                <div className="p-2 rounded bg-slate-800/60 border border-slate-700/60 text-xs">
                  <div className="flex items-center space-x-1.5 text-amber-400 font-medium mb-1">
                    <AlertTriangle className="w-3.5 h-3.5" />
                    <span>GSTR-2B Matching Pending</span>
                  </div>
                  <p className="text-[11px] text-slate-400">1 vendor invoice missing in 2B. Review before filing GSTR-3B.</p>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* User Avatar */}
        <div className="flex items-center space-x-2 pl-2 border-l border-slate-800">
          <div className="w-8 h-8 rounded-full bg-accent text-slate-900 flex items-center justify-center font-bold text-xs ring-2 ring-accent/30">
            RS
          </div>
        </div>
      </div>
    </header>
  );
}
