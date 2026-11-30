"use client";

import React, { useState, useEffect } from "react";
import {
  Network,
  Search,
  Sparkles,
  Scale,
  ShieldCheck,
  Filter,
  Info,
  Maximize2,
  RefreshCw,
  Layers,
  ArrowRight,
  ExternalLink,
  ChevronRight,
  Gavel
} from "lucide-react";

export default function AIGraphExplorer() {
  const [graphData, setGraphData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const [activeSubgraph, setActiveSubgraph] = useState<any>(null);
  const [filterType, setFilterType] = useState<string>("ALL");
  const [activeHops, setActiveHops] = useState<string[]>([]);

  const sampleScenarios = [
    { title: "MSME 45-Day Payment Cliff (S.43B(h))", query: "msme payment delay 45 days 43B" },
    { title: "Foreign SaaS Software Payments (S.195)", query: "foreign software royalty section 195" },
    { title: "Employee PF/ESI Late Deposit (S.36(1)(va))", query: "checkmate services pf esi deposit" },
    { title: "LTCG Equity Post-Budget 2024 (S.112A)", query: "capital gains 112A rate threshold" },
    { title: "GST ITC GSTR-2B Lock (S.16(2)(aa))", query: "gst input tax credit 16(2)(aa) 2B" }
  ];

  const fetchGraph = async () => {
    setLoading(true);
    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/graph-rag/graph-nodes");
      const data = await res.json();
      setGraphData(data);
      if (data.nodes && data.nodes.length > 0) {
        setSelectedNode(data.nodes[0]);
      }
    } catch (e) {
      console.error("Failed to load graph nodes", e);
    } finally {
      setLoading(false);
    }
  };

  const runSubgraphSearch = async (queryText: string) => {
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/v1/graph-rag/subgraph-search?query=${encodeURIComponent(queryText)}`);
      const data = await res.json();
      setActiveSubgraph(data);
      setActiveHops(data.reasoning_path || []);
      if (data.active_nodes && data.active_nodes.length > 0 && graphData?.nodes) {
        const firstActive = graphData.nodes.find((n: any) => n.id === data.active_nodes[0]);
        if (firstActive) setSelectedNode(firstActive);
      }
    } catch (e) {
      console.error("Subgraph search error", e);
    }
  };

  useEffect(() => {
    fetchGraph();
  }, []);

  const filteredNodes = graphData?.nodes?.filter((n: any) => {
    const matchesType = filterType === "ALL" || n.type === filterType;
    const matchesSearch = !searchQuery || 
      n.title.toLowerCase().includes(searchQuery.toLowerCase()) || 
      n.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
      n.id.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesType && matchesSearch;
  }) || [];

  const isNodeActive = (nodeId: string) => {
    if (!activeSubgraph?.active_nodes) return true;
    return activeSubgraph.active_nodes.includes(nodeId);
  };

  const isEdgeActive = (edgeId: string) => {
    if (!activeSubgraph?.active_edges) return false;
    return activeSubgraph.active_edges.includes(edgeId);
  };

  // Node position map
  const nodeMap = new Map();
  graphData?.nodes?.forEach((n: any) => nodeMap.set(n.id, n));

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-[#141544] via-[#1C1E5D] to-[#2E2D8E] rounded-2xl p-6 text-white border border-[#3E3CBA] shadow-lg flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <span className="bg-accent/20 text-accent border border-accent/40 text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase">
              Relational Intelligence
            </span>
            <span className="text-xs text-slate-300 font-mono">Temporal Knowledge Graph & Multi-Hop Path Visualizer</span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight mt-1">TaxOS AI Knowledge Graph Canvas</h1>
          <p className="text-xs text-slate-300 max-w-2xl mt-1">
            Visualizes interconnected Indian taxation statutes, cross-act dependencies, and Supreme Court constitutional precedents.
            Click any node to inspect legal provisos and traverse reasoning paths.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => {
              setActiveSubgraph(null);
              setActiveHops([]);
              fetchGraph();
            }}
            className="flex items-center gap-1.5 bg-slate-800/80 hover:bg-slate-700 text-slate-200 px-3.5 py-2 rounded-xl text-xs font-bold transition border border-slate-700"
          >
            <RefreshCw className="w-3.5 h-3.5" /> Reset Graph View
          </button>
        </div>
      </div>

      {/* Query Bar & Subgraph Illumination */}
      <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm space-y-3">
        <div className="flex flex-col md:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search sections, acts, court judgments (e.g. 115BAC, Checkmate Services, MSME)..."
              className="w-full pl-9 pr-4 py-2 text-xs border border-slate-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-[#1C1E5D]"
            />
          </div>
          <div className="flex items-center gap-2">
            <Filter className="w-4 h-4 text-slate-400" />
            <select
              value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
              className="text-xs border border-slate-300 rounded-xl px-3 py-2 bg-white focus:outline-none"
            >
              <option value="ALL">All Statutory Types</option>
              <option value="ACT">Primary Acts</option>
              <option value="SECTION">Sections</option>
              <option value="CLAUSE">Clauses & Subsections</option>
              <option value="JUDGMENT">Supreme Court Judgments</option>
              <option value="RULE">Rules & Circulars</option>
            </select>
          </div>
        </div>

        {/* Quick Scenario Chips */}
        <div className="pt-1 flex flex-wrap gap-2 items-center">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Illuminate Subgraph:</span>
          {sampleScenarios.map((sc, idx) => (
            <button
              key={idx}
              onClick={() => {
                setSearchQuery(sc.query);
                runSubgraphSearch(sc.query);
              }}
              className="text-[11px] bg-slate-50 hover:bg-purple-50 hover:text-purple-700 border border-slate-200 px-2.5 py-1 rounded-lg transition"
            >
              {sc.title}
            </button>
          ))}
        </div>
      </div>

      {/* Reasoning Path Strip (When active) */}
      {activeHops.length > 0 && (
        <div className="bg-purple-50 rounded-xl p-4 border border-purple-200 flex flex-col md:flex-row items-center gap-3">
          <span className="text-xs font-bold text-purple-900 shrink-0 flex items-center gap-1.5">
            <Sparkles className="w-4 h-4 text-purple-700" /> Active Reasoning Path:
          </span>
          <div className="flex flex-wrap items-center gap-2 text-xs">
            {activeHops.map((hop, hIdx) => (
              <React.Fragment key={hIdx}>
                <span className="bg-white px-2.5 py-1 rounded-lg font-bold text-[#1C1E5D] border border-purple-200 shadow-sm">
                  {hop}
                </span>
                {hIdx < activeHops.length - 1 && <ArrowRight className="w-3.5 h-3.5 text-purple-500" />}
              </React.Fragment>
            ))}
          </div>
        </div>
      )}

      {/* Main Canvas + Node Inspector Drawer */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* SVG Interactive Canvas (Takes 2 Columns) */}
        <div className="lg:col-span-2 bg-[#0E1026] rounded-2xl border border-slate-800 p-4 shadow-xl relative overflow-hidden flex flex-col min-h-[560px]">
          <div className="flex items-center justify-between text-xs text-slate-400 pb-2 border-b border-slate-800">
            <div className="flex items-center gap-2">
              <Network className="w-4 h-4 text-accent" />
              <span className="font-bold text-white">Dynamic Statutory Canvas</span>
              <span className="font-mono text-[10px] text-slate-400">({graphData?.node_count || 0} Nodes • {graphData?.edge_count || 0} Relationships)</span>
            </div>
            <div className="flex items-center gap-3 text-[10px]">
              <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-[#1C1E5D] border border-indigo-400"></span> Act</span>
              <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-[#7C3AED]"></span> Section</span>
              <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-[#D97706]"></span> Supreme Court</span>
              <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-[#059669]"></span> Rules</span>
            </div>
          </div>

          {/* SVG Viewport */}
          <div className="flex-1 w-full relative mt-2 flex items-center justify-center">
            <svg viewBox="0 0 920 600" className="w-full h-full select-none">
              <defs>
                <marker
                  id="arrow"
                  viewBox="0 0 10 10"
                  refX="18"
                  refY="5"
                  markerWidth="6"
                  markerHeight="6"
                  orient="auto-start-reverse"
                >
                  <path d="M 0 0 L 10 5 L 0 10 z" fill="#4B5563" />
                </marker>
                <marker
                  id="arrow-active"
                  viewBox="0 0 10 10"
                  refX="18"
                  refY="5"
                  markerWidth="7"
                  markerHeight="7"
                  orient="auto-start-reverse"
                >
                  <path d="M 0 0 L 10 5 L 0 10 z" fill="#58C034" />
                </marker>
              </defs>

              {/* Render Directed Edges */}
              {graphData?.edges?.map((edge: any) => {
                const source = nodeMap.get(edge.source);
                const target = nodeMap.get(edge.target);
                if (!source || !target) return null;

                const active = isEdgeActive(edge.id) || (selectedNode && (selectedNode.id === edge.source || selectedNode.id === edge.target));

                return (
                  <g key={edge.id} className="transition-all">
                    <line
                      x1={source.x}
                      y1={source.y}
                      x2={target.x}
                      y2={target.y}
                      stroke={active ? "#58C034" : "#262A4E"}
                      strokeWidth={active ? 2.5 : 1.2}
                      strokeDasharray={active ? "4 2" : "none"}
                      markerEnd={active ? "url(#arrow-active)" : "url(#arrow)"}
                    />
                    {active && (
                      <text
                        x={(source.x + target.x) / 2}
                        y={(source.y + target.y) / 2 - 6}
                        fill="#A7F3D0"
                        fontSize="9"
                        fontFamily="monospace"
                        textAnchor="middle"
                        className="bg-black/60 font-bold"
                      >
                        {edge.relationship}
                      </text>
                    )}
                  </g>
                );
              })}

              {/* Render Nodes */}
              {filteredNodes.map((node: any) => {
                const active = isNodeActive(node.id);
                const isSelected = selectedNode?.id === node.id;

                return (
                  <g
                    key={node.id}
                    onClick={() => setSelectedNode(node)}
                    className="cursor-pointer group"
                  >
                    {/* Outer selection ring */}
                    {isSelected && (
                      <circle
                        cx={node.x}
                        cy={node.y}
                        r={node.radius + 8}
                        fill="none"
                        stroke="#58C034"
                        strokeWidth="2.5"
                        strokeDasharray="4 3"
                        className="animate-spin origin-center"
                      />
                    )}

                    {/* Main Node Body */}
                    <circle
                      cx={node.x}
                      cy={node.y}
                      r={node.radius}
                      fill={node.color}
                      stroke={isSelected ? "#FFFFFF" : active ? "#58C034" : "#4B5563"}
                      strokeWidth={active ? 2 : 1}
                      opacity={active ? 1 : 0.35}
                      className="transition-transform group-hover:scale-110"
                    />

                    {/* Node Label Text */}
                    <text
                      x={node.x}
                      y={node.y + node.radius + 12}
                      fill={isSelected ? "#58C034" : active ? "#E2E8F0" : "#64748B"}
                      fontSize="9"
                      fontWeight={isSelected ? "bold" : "normal"}
                      fontFamily="system-ui"
                      textAnchor="middle"
                      className="pointer-events-none"
                    >
                      {node.id.replace("ACT_", "").replace("SEC_", "S.")}
                    </text>
                  </g>
                );
              })}
            </svg>
          </div>
        </div>

        {/* Node Inspector Drawer (Right Column) */}
        <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm flex flex-col justify-between space-y-4">
          {selectedNode ? (
            <div className="space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <span className="text-[10px] font-mono uppercase text-slate-400 font-bold tracking-wider">
                  Node Inspector
                </span>
                <span
                  className="text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase"
                  style={{ backgroundColor: `${selectedNode.color}20`, color: selectedNode.color }}
                >
                  {selectedNode.type}
                </span>
              </div>

              <div>
                <h3 className="text-base font-bold text-[#1C1E5D] leading-snug">
                  {selectedNode.title}
                </h3>
                <span className="text-[11px] text-slate-400 font-mono block mt-1">ID: {selectedNode.id}</span>
              </div>

              {/* Precedence Rank Badge */}
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-100 flex items-center justify-between text-xs">
                <div className="flex items-center gap-2">
                  <Gavel className="w-4 h-4 text-amber-600" />
                  <span className="text-slate-600 font-medium">Precedence Rank</span>
                </div>
                <span className="font-mono font-bold text-slate-900">
                  {selectedNode.precedence_rank === 1 ? "Rank 1 (Supreme Court)" : `Rank ${selectedNode.precedence_rank}`}
                </span>
              </div>

              {/* Authority & Degree Metrics */}
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div className="p-2.5 bg-slate-50 rounded-lg border border-slate-100">
                  <span className="text-[10px] text-slate-400 block font-medium">Issuing Authority</span>
                  <span className="font-bold text-slate-800 text-[11px] block mt-0.5 truncate">{selectedNode.authority}</span>
                </div>
                <div className="p-2.5 bg-slate-50 rounded-lg border border-slate-100">
                  <span className="text-[10px] text-slate-400 block font-medium">Graph Connections</span>
                  <span className="font-bold text-[#1C1E5D] font-mono text-sm block mt-0.5">{selectedNode.degree} Edges</span>
                </div>
              </div>

              {/* Statutory Summary */}
              <div className="space-y-1.5">
                <span className="text-xs font-bold text-slate-700 block">Statutory Scope & Legal Provision:</span>
                <p className="text-xs text-slate-600 leading-relaxed bg-slate-50 p-3 rounded-xl border border-slate-100">
                  {selectedNode.description || "Governing statutory provision enacted by Parliament of India."}
                </p>
              </div>

              {/* Outgoing & Incoming Edges List */}
              <div className="space-y-2 pt-2 border-t border-slate-100">
                <span className="text-xs font-bold text-slate-700 block">Direct Graph Relationships:</span>
                <div className="max-h-40 overflow-y-auto space-y-1.5">
                  {graphData?.edges
                    ?.filter((e: any) => e.source === selectedNode.id || e.target === selectedNode.id)
                    .map((e: any, idx: number) => {
                      const isOut = e.source === selectedNode.id;
                      const otherId = isOut ? e.target : e.source;
                      const otherNode = nodeMap.get(otherId);

                      return (
                        <div
                          key={idx}
                          onClick={() => otherNode && setSelectedNode(otherNode)}
                          className="flex items-center justify-between p-2 rounded-lg bg-slate-50 hover:bg-slate-100 border border-slate-100 text-[11px] cursor-pointer transition"
                        >
                          <span className="font-mono text-purple-700 font-bold">{e.relationship}</span>
                          <span className="text-slate-600 truncate max-w-[140px]">{otherNode?.title || otherId}</span>
                        </div>
                      );
                    })}
                </div>
              </div>
            </div>
          ) : (
            <div className="p-8 text-center text-slate-400 text-xs">
              Select any node on the canvas to inspect its legal relationships and statutory text.
            </div>
          )}

          {/* Bottom Action */}
          <div className="pt-3 border-t border-slate-100">
            <button
              onClick={() => {
                if (selectedNode) runSubgraphSearch(selectedNode.title);
              }}
              className="w-full bg-[#1C1E5D] hover:bg-[#2E2D8E] text-white py-2 rounded-xl text-xs font-bold transition shadow-sm flex items-center justify-center gap-1.5"
            >
              <Sparkles className="w-3.5 h-3.5" /> Trace Multi-Hop From Node
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
