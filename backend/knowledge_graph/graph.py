"""
TaxOS Temporal Statutory Knowledge Graph & Multi-Hop Path Tracer
Builds an interconnected legal knowledge graph connecting Acts, Sections, Amendments,
Subordinate Rules, Judicial Precedents, and Circulars with temporal version validity
and multi-hop reasoning path exploration.
"""

from typing import Dict, List, Any, Optional, Set, Tuple
from collections import deque
import re


class TemporalKnowledgeGraph:
    """
    Advanced property graph representing statutory provisions, amendments,
    judicial precedents, and cross-statute references with temporal awareness.
    """

    def __init__(self):
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.edges: List[Dict[str, Any]] = []
        self._adjacency: Dict[str, List[Dict[str, Any]]] = {}
        self._initialize_statutory_corpus()

    def add_node(
        self,
        node_id: str,
        node_type: str,
        title: str,
        effective_from: str,
        effective_until: Optional[str] = None,
        authority: str = "Parliament of India",
        precedence_rank: int = 1,  # 1: SC Judgment, 2: Bare Act, 3: High Court, 4: Rules, 5: Circular
        description: str = "",
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.nodes[node_id] = {
            "node_id": node_id,
            "type": node_type,
            "title": title,
            "effective_from": effective_from,
            "effective_until": effective_until,
            "authority": authority,
            "precedence_rank": precedence_rank,
            "description": description,
            "metadata": metadata or {}
        }
        if node_id not in self._adjacency:
            self._adjacency[node_id] = []

    def add_edge(
        self,
        source_id: str,
        target_id: str,
        relationship: str,
        effective_date: str,
        citation: str = "",
        weight: float = 1.0,
        condition_rule: Optional[str] = None
    ):
        edge_data = {
            "source": source_id,
            "target": target_id,
            "relationship": relationship,
            "effective_date": effective_date,
            "citation": citation,
            "weight": weight,
            "condition_rule": condition_rule
        }
        self.edges.append(edge_data)
        if source_id not in self._adjacency:
            self._adjacency[source_id] = []
        self._adjacency[source_id].append(edge_data)

    def _initialize_statutory_corpus(self):
        # ======================================================================
        # 1. PRIMARY ACTS & LEGISLATION
        # ======================================================================
        self.add_node("ACT_ITA_1961", "ACT", "Income-tax Act, 1961", "1962-04-01", authority="Parliament of India", precedence_rank=2)
        self.add_node("ACT_CGST_2017", "ACT", "Central Goods and Services Tax Act, 2017", "2017-07-01", authority="Parliament of India", precedence_rank=2)
        self.add_node("ACT_FA_2024", "FINANCE_ACT", "Finance (No. 2) Act, 2024", "2024-08-16", authority="Parliament of India", precedence_rank=2)
        self.add_node("ACT_MSMED_2006", "ACT", "Micro, Small and Medium Enterprises Development Act, 2006", "2006-10-02", authority="Parliament of India", precedence_rank=2)

        # ======================================================================
        # 2. SECTIONS & PROVISIONS
        # ======================================================================
        self.add_node(
            "SEC_115BAC", "SECTION", "Section 115BAC: Default Concessional Tax Regime for Individuals/HUF",
            "2020-04-01", authority="Parliament of India", precedence_rank=2,
            description="Prescribes progressive slab rates with standard deduction increased to ₹75,000 for AY 2025-26."
        )
        self.add_node(
            "SEC_16_IA", "SUBSECTION", "Section 16(ia): Standard Deduction on Salary",
            "2018-04-01", authority="Parliament of India", precedence_rank=2,
            description="Standard deduction of ₹75,000 under New Regime (AY 2025-26) or ₹50,000 under Old Regime."
        )
        self.add_node(
            "SEC_112A", "SECTION", "Section 112A: Tax on Long-Term Capital Gains on Listed Securities",
            "2018-04-01", authority="Parliament of India", precedence_rank=2,
            description="Levies 12.5% tax on LTCG exceeding ₹1,25,000 for transfers on or after 23-July-2024."
        )
        self.add_node(
            "SEC_111A", "SECTION", "Section 111A: Tax on Short-Term Capital Gains on Listed Securities",
            "2004-10-01", authority="Parliament of India", precedence_rank=2,
            description="Levies 20% tax on STCG for transfers on or after 23-July-2024 (increased from 15%)."
        )
        self.add_node(
            "SEC_43B", "SECTION", "Section 43B: Statutory Deductions Only Allowed on Actual Payment",
            "1984-04-01", authority="Parliament of India", precedence_rank=2,
            description="Restricts deduction of certain sums to actual payment basis."
        )
        self.add_node(
            "SEC_43B_H", "CLAUSE", "Section 43B(h): Payments Due to Micro and Small Enterprises",
            "2024-04-01", authority="Parliament of India", precedence_rank=2,
            description="Disallows payments to Micro/Small enterprises delayed beyond Section 15 MSMED timeline (15/45 days)."
        )
        self.add_node(
            "SEC_15_MSMED", "SECTION", "Section 15 of MSMED Act: Liability of Buyer to Make Payment",
            "2006-10-02", authority="Parliament of India", precedence_rank=2,
            description="Mandates payment within agreed period (max 45 days) or within 15 days if no agreement."
        )
        self.add_node(
            "SEC_32", "SECTION", "Section 32: Depreciation on Business Capital Assets",
            "1962-04-01", authority="Parliament of India", precedence_rank=2,
            description="Allows 15% normal depreciation on plant and machinery; 50% rate if put to use < 180 days."
        )
        self.add_node(
            "SEC_32_1_IIA", "SUBSECTION", "Section 32(1)(iia): Additional Depreciation for Manufacturing",
            "2003-04-01", authority="Parliament of India", precedence_rank=2,
            description="Allows 20% additional depreciation on new plant and machinery installed in manufacturing."
        )
        self.add_node(
            "SEC_36_1_VA", "SUBSECTION", "Section 36(1)(va): Deduction for Employees' Welfare Contributions",
            "1988-04-01", authority="Parliament of India", precedence_rank=2,
            description="Requires deposit of employee PF/ESI contributions on or before statutory due date under welfare act."
        )
        self.add_node(
            "SEC_195", "SECTION", "Section 195: Withholding Tax on Non-Resident Payments",
            "1962-04-01", authority="Parliament of India", precedence_rank=2,
            description="Requires tax deduction at source on payments of royalties, technical fees, or income to non-residents."
        )
        self.add_node(
            "SEC_16_CGST", "SECTION", "Section 16: Eligibility and Conditions for Taking ITC under GST",
            "2017-07-01", authority="Parliament of India", precedence_rank=2,
            description="Governs entitlement and blocking of Input Tax Credit."
        )
        self.add_node(
            "SEC_16_2_AA", "CLAUSE", "Section 16(2)(aa): Mandatory GSTR-2B ITC Matching",
            "2022-01-01", authority="Parliament of India", precedence_rank=2,
            description="Blocks recipient ITC unless supplier has furnished invoice details in GSTR-1 and reflected in GSTR-2B."
        )
        self.add_node(
            "SEC_17_5", "SUBSECTION", "Section 17(5): Blocked Credits under GST",
            "2017-07-01", authority="Parliament of India", precedence_rank=2,
            description="Lists non-creditable purchases including motor vehicles for personal use, food and beverages, club memberships."
        )

        # ======================================================================
        # 3. LANDMARK JUDICIAL PRECEDENTS & CIRCULARS (Rank 1 & 5)
        # ======================================================================
        self.add_node(
            "JUDGMENT_CHECKMATE", "JUDGMENT", "Checkmate Services P. Ltd. v. CIT [2022] 448 ITR 518 (SC)",
            "2022-10-12", authority="Supreme Court of India", precedence_rank=1,
            description="Supreme Court ruled Section 43B cannot override Section 36(1)(va). Employee PF/ESI deposited late is permanently disallowed."
        )
        self.add_node(
            "JUDGMENT_ENG_ANALYSIS", "JUDGMENT", "Engineering Analysis Centre of Excellence v. CIT (SC 2021)",
            "2021-03-02", authority="Supreme Court of India", precedence_rank=1,
            description="Supreme Court held purchase of off-the-shelf foreign software is a sale of copyrighted article, NOT royalty under Section 195."
        )
        self.add_node(
            "CIRCULAR_MSME_TRADERS", "CIRCULAR", "MSME Office Memorandum No. 5/2(2)/2021-E/P Policy",
            "2021-07-02", authority="Ministry of MSME", precedence_rank=5,
            description="Clarifies wholesale and retail traders on Udyam are eligible only for Priority Sector Lending, not Section 15 payment protections."
        )

        # ======================================================================
        # 4. RELATIONSHIP EDGES (Multi-Hop Graph Topology)
        # ======================================================================
        self.add_edge("ACT_FA_2024", "SEC_115BAC", "AMENDED_BY", "2024-07-23", "Increased standard deduction to ₹75,000 for AY 2025-26")
        self.add_edge("SEC_115BAC", "SEC_16_IA", "INCORPORATES", "2024-07-23", "Standard deduction applicable to new regime salary income")
        self.add_edge("ACT_FA_2024", "SEC_112A", "AMENDED_BY", "2024-07-23", "Increased threshold to ₹1.25L and rate to 12.5%")
        self.add_edge("ACT_FA_2024", "SEC_111A", "AMENDED_BY", "2024-07-23", "Increased short-term rate to 20%")

        # MSME 43B(h) Multi-Hop
        self.add_edge("SEC_43B", "SEC_43B_H", "CONTAINS_CLAUSE", "2024-04-01", "Inserted via Finance Act, 2023")
        self.add_edge("SEC_43B_H", "SEC_15_MSMED", "REFERENCES", "2024-04-01", "MSMED Act Section 15 payment timeline (15/45 days)")
        self.add_edge("SEC_43B_H", "CIRCULAR_MSME_TRADERS", "EXCEPTED_BY", "2021-07-02", "Traders excluded from delayed payment disallowance")

        # CapEx Depreciation Multi-Hop
        self.add_edge("SEC_32", "SEC_32_1_IIA", "EXTENDED_BY", "2003-04-01", "Additional 20% depreciation for manufacturing units")

        # Foreign Software Payments Multi-Hop
        self.add_edge("SEC_195", "JUDGMENT_ENG_ANALYSIS", "INTERPRETED_BY", "2021-03-02", "Software distribution rights vs copyrighted article sale")

        # PF/ESI Employee Contribution Conflict Resolution
        self.add_edge("SEC_43B", "JUDGMENT_CHECKMATE", "CONFLICT_RESOLVED_BY", "2022-10-12", "Section 43B does not extend due date for Section 36(1)(va)")
        self.add_edge("JUDGMENT_CHECKMATE", "SEC_36_1_VA", "MANDATES_COMPLIANCE", "2022-10-12", "Must deposit on or before welfare act due date")

        # GST Invoices Multi-Hop
        self.add_edge("SEC_16_CGST", "SEC_16_2_AA", "RESTRICTED_BY", "2022-01-01", "ITC strictly conditioned on supplier GSTR-1 & GSTR-2B reflection")

    def find_reasoning_paths(
        self,
        query: str,
        financial_year: str = "2024-25",
        max_hops: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Explores multi-hop reasoning subgraphs connecting query concepts
        to applicable statutory sections, exceptions, circulars, and judicial precedents.
        """
        query_lower = query.lower()
        matched_seeds: List[str] = []

        # Find seed nodes directly matching query keywords
        for node_id, node in self.nodes.items():
            text_corpus = f"{node_id} {node['title']} {node['description']}".lower()
            tokens = re.findall(r"\w+", query_lower)
            if any(t in text_corpus for t in tokens if len(t) > 3):
                matched_seeds.append(node_id)

        if not matched_seeds:
            return []

        year_end = f"20{financial_year.split('-')[1]}-03-31" if "-" in financial_year else f"{financial_year}-03-31"
        discovered_paths: List[Dict[str, Any]] = []

        for seed in matched_seeds[:4]:
            queue: deque = deque([(seed, [seed], [None])])
            visited: Set[str] = {seed}

            while queue:
                curr_node, path, edge_path = queue.popleft()

                if len(path) > 1:
                    # Score and format this reasoning path
                    nodes_in_path = [self.nodes[n] for n in path]
                    is_temporally_valid = all(
                        n["effective_from"] <= year_end and
                        (not n["effective_until"] or n["effective_until"] >= f"20{financial_year.split('-')[0]}-04-01")
                        for n in nodes_in_path
                    )

                    if is_temporally_valid:
                        discovered_paths.append({
                            "seed": seed,
                            "hops": len(path) - 1,
                            "path_nodes": [n["title"] for n in nodes_in_path],
                            "path_ids": path,
                            "edges": [e for e in edge_path if e is not None],
                            "highest_authority": min(n["precedence_rank"] for n in nodes_in_path),
                            "statutory_citations": [n["title"] for n in nodes_in_path if n["type"] in ["SECTION", "SUBSECTION", "CLAUSE", "JUDGMENT"]]
                        })

                if len(path) - 1 < max_hops:
                    for edge in self._adjacency.get(curr_node, []):
                        neighbor = edge["target"]
                        if neighbor not in visited and neighbor in self.nodes:
                            visited.add(neighbor)
                            queue.append((neighbor, path + [neighbor], edge_path + [edge]))

        # Sort paths by highest authority (Supreme Court = 1, Bare Act = 2) and hop depth
        discovered_paths.sort(key=lambda p: (p["highest_authority"], -p["hops"]))
        return discovered_paths[:5]
