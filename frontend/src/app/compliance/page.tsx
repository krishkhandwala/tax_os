"use client";

import React, { useState, useEffect } from "react";
import {
  CalendarCheck2,
  Calendar,
  Clock,
  CheckCircle2,
  AlertTriangle,
  Building,
  Filter,
  Check
} from "lucide-react";
import { formatDate } from "@/lib/formatters";
import { fetchApi } from "@/lib/api";

export default function ComplianceCentrePage() {
  const [tasks, setTasks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [filterCategory, setFilterCategory] = useState("ALL");

  useEffect(() => {
    async function loadTasks() {
      try {
        const res = await fetchApi<any[]>("/api/v1/compliance/tasks");
        setTasks(res);
      } catch (err) {
        console.error("Compliance load error:", err);
      } finally {
        setLoading(false);
      }
    }
    loadTasks();
  }, []);

  function toggleTaskStatus(taskId: string) {
    setTasks((prev) =>
      prev.map((t) =>
        t.id === taskId
          ? { ...t, status: t.status === "COMPLETED" ? "PENDING" : "COMPLETED" }
          : t
      )
    );
  }

  const filteredTasks = tasks.filter((t) => {
    if (filterCategory !== "ALL" && t.task_category !== filterCategory) return false;
    return true;
  });

  return (
    <div className="max-w-6xl mx-auto space-y-6 pb-12">
      {/* Header */}
      <div className="pb-3 border-b border-slate-800 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <CalendarCheck2 className="w-5 h-5 text-emerald-400" />
            <span>Statutory Compliance Calendar & Deadlines</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Statutory timelines for Income Tax return filing, Advance Tax installments, GSTR-3B, and quarterly TDS returns.
          </p>
        </div>

        {/* Category Filter */}
        <div className="flex items-center space-x-1.5 bg-slate-900 border border-slate-800 p-1.5 rounded-lg text-xs">
          {["ALL", "INCOME_TAX", "ADVANCE_TAX", "GST", "TDS"].map((cat) => (
            <button
              key={cat}
              onClick={() => setFilterCategory(cat)}
              className={`px-2.5 py-1 rounded text-[11px] font-medium transition-colors ${
                filterCategory === cat
                  ? "bg-emerald-600 text-white font-semibold"
                  : "bg-slate-800 text-slate-400 hover:text-slate-200"
              }`}
            >
              {cat.replace("_", " ")}
            </button>
          ))}
        </div>
      </div>

      {/* Compliance Task Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {filteredTasks.map((t) => (
          <div
            key={t.id}
            className={`p-4 rounded-lg border text-xs transition-all ${
              t.status === "COMPLETED"
                ? "bg-slate-900/60 border-slate-800 opacity-80"
                : "bg-slate-900 border-slate-800 shadow-sm"
            }`}
          >
            <div className="flex items-start justify-between mb-2">
              <div className="space-y-1">
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                  {t.statutory_form || t.task_category}
                </span>
                <h3 className={`font-semibold text-sm ${t.status === "COMPLETED" ? "line-through text-slate-400" : "text-white"}`}>
                  {t.title}
                </h3>
              </div>
              <button
                onClick={() => toggleTaskStatus(t.id)}
                className={`p-1.5 rounded-md border transition-colors ${
                  t.status === "COMPLETED"
                    ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
                    : "bg-slate-800 border-slate-700 text-slate-400 hover:text-white"
                }`}
                title={t.status === "COMPLETED" ? "Mark Pending" : "Mark Completed"}
              >
                <Check className="w-4 h-4" />
              </button>
            </div>

            <p className="text-slate-400 text-xs mb-3 leading-relaxed">{t.description}</p>

            <div className="flex items-center justify-between text-[11px] border-t border-slate-800 pt-2 font-mono">
              <span className="text-slate-400 flex items-center space-x-1">
                <Clock className="w-3.5 h-3.5 text-slate-500" />
                <span>Statutory Due Date: <strong className="text-slate-200">{formatDate(t.due_date)}</strong></span>
              </span>
              <span className={`font-semibold ${t.status === "COMPLETED" ? "text-emerald-400" : "text-amber-400"}`}>
                {t.status}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
