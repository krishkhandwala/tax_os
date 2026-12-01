"use client";

import React, { useState, useEffect } from "react";
import {
  Network,
  Search,
  Sparkles,
  Filter,
  RefreshCw,
  ArrowRight,
  Gavel,
  Terminal,
  Database,
  Play,
  Layers
} from "lucide-react";

export default function AIGraphExplorer() {
  const [graphData, setGraphData] = useState<any>(null);
  const [diagnostics, setDiagnostics] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const [activeSubgraph, setActiveSubgraph] = useState<any>(null);
  const [filterType, setFilterType] = useState<string>("ALL");
  const [activeHops, setActiveHops] = useState<string[]>([]);
  const [activeTab, setActiveTab] = useState<string>("canvas");

  // Live OpenCypher Console state
  const [cypherQuery, setCypherQuery] = useState<string>(
    "MATCH (a:Provision)-[r:RELATES_TO]->(b:Provision) WHERE b.node_type = 'JUDGMENT' RETURN a.node_id, r.relationship, b.title, b.precedence_rank LIMIT 10"
  );
  const [cypherResult, setCypherResult] = useState<any>(null);
  const [cypherLoading, setCypherLoading] = useState<boolean>(false);

  const sampleScenarios = [
    { title: "MSME 45-Day Cliff (S.43B(h))", query: "msme payment delay 45 days 43B" },
    { title: "Mall Construction GST ITC (Safari Retreats SC)", query: "shopping mall construction ITC GST 17(5)" },
    { title: "Foreign SaaS Royalty (Engineering Analysis SC)", query: "foreign software royalty section 195" },
    { title: "Employee PF Late Deposit (Checkmate SC)", query: "checkmate services employee pf esi deposit" },
    { title: "Budget 2024 LTCG Equity (S.112A)", query: "capital gains 112A 12.5% threshold 87A" }
  ];

  const cypherPresets = [
    {
      label: "All Supreme Court Precedents",
      query: "MATCH (a:Provision)-[r:RELATES_TO]->(b:Provision) WHERE b.node_type = 'JUDGMENT' RETURN a.node_id, r.relationship, b.title LIMIT 10"
    },
    {
      label: "Finance (No. 2) Act, 2024 Amendments",
      query: "MATCH (a:Provision {node_id: 'ACT_FA_2024'})-[r:RELATES_TO]->(b:Provision) RETURN b.node_id, b.title, r.citation"
    },
    {
      label: "GST ITC & Penalty Network",
      query: "MATCH (a:Provision)-[r:RELATES_TO]->(b:Provision) WHERE a.node_id CONTAINS 'CGST' OR a.node_id CONTAINS '16_' RETURN a.node_id, r.relationship, b.node_id, r.citation LIMIT 15"
    },
    {
      label: "Top PageRank Statutory Hubs",
      query: "MATCH (p:Provision) RETURN p.node_id, p.title, p.community_id, p.pagerank ORDER BY p.pagerank DESC LIMIT 10"
    }
  ];

  const fetchGraph = async () => {
    setLoading(true);
    try {
      const [resGraph, resDiag] = await Promise.all([
        fetch("http://127.0.0.1:8000/api/v1/graph-rag/graph-nodes").then(r => r.json()),
        fetch("http://127.0.0.1:8000/api/v1/graph-rag/diagnostics").then(r => r.json()).catch(() => null)
      ]);
      setGraphData(resGraph);
      setDiagnostics(resDiag);
      if (resGraph.nodes && resGraph.nodes.length > 0) {
        setSelectedNode(resGraph.nodes[0]);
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

  const runCypher = async (q?: string) => {
    const queryStr = q || cypherQuery;
    setCypherLoading(true);
    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/graph-rag/cypher", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cypher: queryStr })
      });
      const data = await res.json();
      setCypherResult(data);
    } catch (e) {
      setCypherResult({ detail: String(e) });
    } finally {
      setCypherLoading(false);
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

  const nodeMap = new Map();
  graphData?.nodes?.forEach((n: any) => nodeMap.set(n.id, n));

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-[#141544] via-[#1C1E5D] to-[#2E2D8E] rounded-2xl p-6 text-white border border-[#3E3CBA] shadow-lg flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="bg-accent/20 text-accent border border-accent/40 text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase">
              KùzuDB OpenCypher + NetworkX HippoRAG
            </span>
            <span className="text-xs text-slate-300 font-mono">
              {graphData?.node_count || 58} Nodes • {graphData?.edge_count || 58} Edges • {graphData?.community_count || 10} Louvain Communities
            </span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight mt-1">TaxOS AI Knowledge Graph Engine</h1>
          <p className="text-xs text-slate-300 max-w-2xl mt-1">
            Persistent C++ Graph Database (KùzuDB) paired with NetworkX Personalized PageRank (HippoRAG), Louvain Community Detection,
            and optional external Neo4j AuraDB synchronization.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => {
              setActiveSubgraph(null);
              setActiveHops([]);
              setSearchQuery("");
              fetchGraph();
            }}
            className="flex items-center gap-1.5 bg-slate-800/80 hover:bg-slate-700 text-slate-200 px-3.5 py-2 rounded-xl text-xs font-bold transition border border-slate-700"
          >
            <RefreshCw className="w-3.5 h-3.5" /> Reset Graph
          </button>
        </div>
      </div>

      {/* Mode Tabs */}
      <div className="flex border-b border-slate-200 gap-6 text-xs font-bold">
        {[
          { id: "canvas", label: "Interactive Spring Canvas & HippoRAG", icon: Network },
          { id: "cypher", label: "Live OpenCypher Console (KùzuDB)", icon: Terminal },
          { id: "communities", label: "Louvain Legal Communities (GraphRAG)", icon: Layers }
        ].map(tab => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => {
                setActiveTab(tab.id);
                if (tab.id === "cypher" && !cypherResult) runCypher();
              }}
              className={`flex items-center gap-2 pb-3 transition ${
                activeTab === tab.id
                  ? "border-b-2 border-accent text-[#1C1E5D] font-extrabold"
                  : "text-slate-500 hover:text-slate-800"
              }`}
            >
              <Icon className="w-4 h-4" />
              {tab.label}
            </button>
          );
        })}
      </div>

      {/* TAB 1: INTERACTIVE SPRING CANVAS */}
      {activeTab === "canvas" && (
        <>
          <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm space-y-3">
            <div className="flex flex-col md:flex-row gap-3">
              <div className="relative flex-1">
                <Search className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && searchQuery && runSubgraphSearch(searchQuery)}
                  placeholder="Enter any natural-language tax question to illuminate via HippoRAG Personalized PageRank..."
                  className="w-full pl-9 pr-4 py-2 text-xs border border-slate-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-[#1C1E5D]"
                />
              </div>
              <button
                onClick={() => searchQuery && runSubgraphSearch(searchQuery)}
                className="bg-[#1C1E5D] hover:bg-[#2E2D8E] text-white px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-1.5"
              >
                <Sparkles className="w-3.5 h-3.5" /> Run HippoRAG PPR
              </button>
              <div className="flex items-center gap-2">
                <Filter className="w-4 h-4 text-slate-400" />
                <select
                  value={filterType}
                  onChange={(e) => setFilterType(e.target.value)}
                  className="text-xs border border-slate-300 rounded-xl px-3 py-2 bg-white focus:outline-none"
                >
                  <option value="ALL">All Types ({graphData?.node_count || 0})</option>
                  <option value="ACT">Primary Acts</option>
                  <option value="FINANCE_ACT">Finance Acts</option>
                  <option value="SECTION">Sections</option>
                  <option value="SUBSECTION">Subsections</option>
                  <option value="CLAUSE">Clauses</option>
                  <option value="JUDGMENT">Supreme Court Judgments</option>
                  <option value="CIRCULAR">Circulars & Notifications</option>
                </select>
              </div>
            </div>

            <div className="pt-1 flex flex-wrap gap-2 items-center">
              <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">HippoRAG Subgraph Tests:</span>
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

          {activeHops.length > 0 && (
            <div className="bg-purple-50 rounded-xl p-4 border border-purple-200 flex flex-col md:flex-row items-center gap-3">
              <span className="text-xs font-bold text-purple-900 shrink-0 flex items-center gap-1.5">
                <Sparkles className="w-4 h-4 text-purple-700" /> HippoRAG PPR Subgraph Path:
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

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 bg-[#0E1026] rounded-2xl border border-slate-800 p-4 shadow-xl relative overflow-hidden flex flex-col min-h-[560px]">
              <div className="flex items-center justify-between text-xs text-slate-400 pb-2 border-b border-slate-800">
                <div className="flex items-center gap-2">
                  <Network className="w-4 h-4 text-accent" />
                  <span className="font-bold text-white">Force-Directed Statutory Graph (NetworkX Spring Layout)</span>
                </div>
                <div className="flex items-center gap-3 text-[10px]">
                  <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-[#1C1E5D] border border-indigo-400"></span> Act</span>
                  <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-[#7C3AED]"></span> Section</span>
                  <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-[#D97706]"></span> SC Judgment</span>
                  <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-[#DC2626]"></span> Circular</span>
                </div>
              </div>

              <div className="flex-1 w-full relative mt-2 flex items-center justify-center">
                <svg viewBox="0 0 920 600" className="w-full h-full select-none">
                  <defs>
                    <marker id="arrow" viewBox="0 0 10 10" refX="18" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
                      <path d="M 0 0 L 10 5 L 0 10 z" fill="#4B5563" />
                    </marker>
                    <marker id="arrow-active" viewBox="0 0 10 10" refX="18" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                      <path d="M 0 0 L 10 5 L 0 10 z" fill="#58C034" />
                    </marker>
                  </defs>

                  {graphData?.edges?.map((edge: any) => {
                    const source = nodeMap.get(edge.source);
                    const target = nodeMap.get(edge.target);
                    if (!source || !target) return null;
                    const active = isEdgeActive(edge.id) || (selectedNode && (selectedNode.id === edge.source || selectedNode.id === edge.target));
                    return (
                      <g key={edge.id}>
                        <line
                          x1={source.x} y1={source.y} x2={target.x} y2={target.y}
                          stroke={active ? "#58C034" : "#262A4E"}
                          strokeWidth={active ? 2.2 : 1.0}
                          strokeDasharray={active ? "4 2" : "none"}
                          markerEnd={active ? "url(#arrow-active)" : "url(#arrow)"}
                        />
                        {active && (
                          <text
                            x={(source.x + target.x) / 2}
                            y={(source.y + target.y) / 2 - 5}
                            fill="#A7F3D0" fontSize="8" fontFamily="monospace" textAnchor="middle"
                          >
                            {edge.relationship}
                          </text>
                        )}
                      </g>
                    );
                  })}

                  {filteredNodes.map((node: any) => {
                    const active = isNodeActive(node.id);
                    const isSelected = selectedNode?.id === node.id;
                    return (
                      <g key={node.id} onClick={() => setSelectedNode(node)} className="cursor-pointer group">
                        {isSelected && (
                          <circle cx={node.x} cy={node.y} r={node.radius + 7} fill="none" stroke="#58C034" strokeWidth="2.2" strokeDasharray="4 3" />
                        )}
                        <circle
                          cx={node.x} cy={node.y} r={Math.max(10, node.radius - 4)}
                          fill={node.color}
                          stroke={isSelected ? "#FFFFFF" : active ? "#58C034" : "#4B5563"}
                          strokeWidth={active ? 2 : 1}
                          opacity={active ? 1 : 0.25}
                        />
                        <text
                          x={node.x} y={node.y + Math.max(10, node.radius - 4) + 10}
                          fill={isSelected ? "#58C034" : active ? "#E2E8F0" : "#64748B"}
                          fontSize="8" fontWeight={isSelected ? "bold" : "normal"} textAnchor="middle"
                          className="pointer-events-none"
                        >
                          {node.id.replace("ACT_", "").replace("SEC_", "S.").replace("JUDGMENT_", "SC:")}
                        </text>
                      </g>
                    );
                  })}
                </svg>
              </div>
            </div>

            {/* Node Inspector */}
            <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm flex flex-col justify-between space-y-4">
              {selectedNode ? (
                <div className="space-y-3">
                  <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                    <span className="text-[10px] font-mono uppercase text-slate-400 font-bold">Node Inspector</span>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase"
                      style={{ backgroundColor: `${selectedNode.color}20`, color: selectedNode.color }}>
                      {selectedNode.type}
                    </span>
                  </div>

                  <div>
                    <h3 className="text-sm font-bold text-[#1C1E5D] leading-snug">{selectedNode.title}</h3>
                    <span className="text-[10px] text-slate-400 font-mono block mt-1">
                      ID: {selectedNode.id} • Effective: {selectedNode.effective_from}
                    </span>
                  </div>

                  <div className="p-2.5 bg-slate-50 rounded-xl border border-slate-100 flex items-center justify-between text-xs">
                    <div className="flex items-center gap-1.5">
                      <Gavel className="w-3.5 h-3.5 text-amber-600" />
                      <span className="text-slate-600 font-medium">Constitutional Rank</span>
                    </div>
                    <span className="font-mono font-bold text-slate-900">
                      {selectedNode.precedence_rank === 1 ? "Rank 1 (Supreme Court)" : `Rank ${selectedNode.precedence_rank}`}
                    </span>
                  </div>

                  <div className="grid grid-cols-3 gap-2 text-xs">
                    <div className="p-2 bg-slate-50 rounded-lg border border-slate-100">
                      <span className="text-[9px] text-slate-400 block">PageRank</span>
                      <span className="font-mono font-bold text-[#1C1E5D]">{selectedNode.pagerank}</span>
                    </div>
                    <div className="p-2 bg-slate-50 rounded-lg border border-slate-100">
                      <span className="text-[9px] text-slate-400 block">Community</span>
                      <span className="font-mono font-bold text-purple-700">#{selectedNode.community_id}</span>
                    </div>
                    <div className="p-2 bg-slate-50 rounded-lg border border-slate-100">
                      <span className="text-[9px] text-slate-400 block">Edges</span>
                      <span className="font-mono font-bold text-slate-800">{selectedNode.degree}</span>
                    </div>
                  </div>

                  <p className="text-xs text-slate-600 leading-relaxed bg-slate-50 p-3 rounded-xl border border-slate-100">
                    {selectedNode.description || "Primary statutory provision."}
                  </p>

                  <div className="space-y-1.5 pt-1 border-t border-slate-100">
                    <span className="text-xs font-bold text-slate-700 block">Connected Edges:</span>
                    <div className="max-h-36 overflow-y-auto space-y-1">
                      {graphData?.edges
                        ?.filter((e: any) => e.source === selectedNode.id || e.target === selectedNode.id)
                        .map((e: any, idx: number) => {
                          const otherId = e.source === selectedNode.id ? e.target : e.source;
                          const otherNode = nodeMap.get(otherId);
                          return (
                            <div
                              key={idx}
                              onClick={() => otherNode && setSelectedNode(otherNode)}
                              className="flex items-center justify-between p-2 rounded-lg bg-slate-50 hover:bg-slate-100 border border-slate-100 text-[11px] cursor-pointer"
                            >
                              <span className="font-mono text-purple-700 font-bold">{e.relationship}</span>
                              <span className="text-slate-600 truncate max-w-[140px]">{otherNode?.id || otherId}</span>
                            </div>
                          );
                        })}
                    </div>
                  </div>
                </div>
              ) : null}

              <button
                onClick={() => selectedNode && runSubgraphSearch(selectedNode.title)}
                className="w-full bg-[#1C1E5D] hover:bg-[#2E2D8E] text-white py-2 rounded-xl text-xs font-bold transition flex items-center justify-center gap-1.5"
              >
                <Sparkles className="w-3.5 h-3.5" /> Trace HippoRAG PPR From Node
              </button>
            </div>
          </div>
        </>
      )}

      {/* TAB 2: LIVE OPENCYPHER CONSOLE (KUZUDB) */}
      {activeTab === "cypher" && (
        <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-2">
            <div>
              <h2 className="text-sm font-bold text-[#1C1E5D] flex items-center gap-2">
                <Database className="w-4 h-4 text-accent" /> Live KùzuDB OpenCypher Console
              </h2>
              <p className="text-xs text-slate-500">
                Execute real OpenCypher graph queries directly against the persistent embedded KùzuDB database (`backend/data/taxos_kuzu_db`).
              </p>
            </div>
            <span className="text-[11px] font-mono bg-emerald-50 text-emerald-700 border border-emerald-200 px-3 py-1 rounded-full font-bold">
              KùzuDB v{diagnostics?.graph_engine?.kuzu_db?.version || "0.11.3"} Active
            </span>
          </div>

          <div className="flex flex-wrap gap-2">
            {cypherPresets.map((p, idx) => (
              <button
                key={idx}
                onClick={() => {
                  setCypherQuery(p.query);
                  runCypher(p.query);
                }}
                className="text-[11px] bg-slate-50 hover:bg-indigo-50 hover:text-indigo-700 border border-slate-200 px-2.5 py-1 rounded-lg font-medium"
              >
                {p.label}
              </button>
            ))}
          </div>

          <textarea
            rows={3}
            value={cypherQuery}
            onChange={(e) => setCypherQuery(e.target.value)}
            className="w-full bg-slate-900 text-emerald-300 font-mono text-xs p-4 rounded-xl border border-slate-700 focus:outline-none"
          />

          <div className="flex justify-end">
            <button
              onClick={() => runCypher()}
              disabled={cypherLoading}
              className="bg-accent hover:bg-emerald-600 text-white px-5 py-2 rounded-xl text-xs font-bold flex items-center gap-1.5"
            >
              <Play className="w-3.5 h-3.5 fill-white" /> {cypherLoading ? "Executing..." : "Run OpenCypher Query"}
            </button>
          </div>

          {cypherResult && (
            <div className="space-y-2">
              {cypherResult.detail ? (
                <div className="p-3 bg-red-50 text-red-700 rounded-xl text-xs font-mono border border-red-200">
                  {cypherResult.detail}
                </div>
              ) : (
                <div className="overflow-x-auto border border-slate-200 rounded-xl">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-50 border-b border-slate-200 font-mono text-[11px] text-slate-600">
                      <tr>
                        {cypherResult.columns?.map((col: string) => (
                          <th key={col} className="px-3 py-2">{col}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {cypherResult.rows?.map((row: any, rIdx: number) => (
                        <tr key={rIdx} className="hover:bg-slate-50">
                          {cypherResult.columns?.map((col: string) => (
                            <td key={col} className="px-3 py-2 font-mono text-[11px] text-slate-700">
                              {String(row[col])}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* TAB 3: LOUVAIN COMMUNITIES */}
      {activeTab === "communities" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {graphData?.communities?.map((c: any) => (
            <div key={c.community_id} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono font-bold text-purple-700 bg-purple-50 px-2.5 py-0.5 rounded-full">
                  Community #{c.community_id} • {c.size} Provisions
                </span>
                <span className="text-[10px] font-mono text-slate-400">Hub: {c.hub_node}</span>
              </div>
              <h3 className="text-sm font-bold text-[#1C1E5D]">{c.hub_title}</h3>
              <p className="text-xs text-slate-500">{c.summary}</p>
              <div className="flex flex-wrap gap-1.5 pt-2">
                {c.members.map((m: string) => (
                  <span key={m} className="text-[10px] font-mono bg-slate-100 text-slate-700 px-2 py-0.5 rounded">
                    {m}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
