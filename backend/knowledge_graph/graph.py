"""
TaxOS Temporal Statutory Knowledge Graph
Maintains relationships between Acts, Sections, Amendments, Rules, Judgments, and Effective Dates.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime


class TemporalKnowledgeGraph:
    """Represents statutory relationships with temporal version validity."""

    def __init__(self):
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.edges: List[Dict[str, Any]] = []
        self._initialize_core_statutory_graph()

    def add_node(self, node_id: str, node_type: str, title: str, effective_from: str, effective_until: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None):
        self.nodes[node_id] = {
            "node_id": node_id,
            "type": node_type,
            "title": title,
            "effective_from": effective_from,
            "effective_until": effective_until,
            "metadata": metadata or {}
        }

    def add_edge(self, source_id: str, target_id: str, relationship: str, effective_date: str, citation: str = ""):
        self.edges.append({
            "source": source_id,
            "target": target_id,
            "relationship": relationship,
            "effective_date": effective_date,
            "citation": citation
        })

    def _initialize_core_statutory_graph(self):
        # 1. Acts
        self.add_node("ACT_ITA_1961", "ACT", "Income-tax Act, 1961", "1962-04-01")
        self.add_node("ACT_CGST_2017", "ACT", "Central Goods and Services Tax Act, 2017", "2017-07-01")
        self.add_node("ACT_FA_2024", "FINANCE_ACT", "Finance (No. 2) Act, 2024", "2024-08-16")
        self.add_node("ACT_MSMED_2006", "ACT", "MSMED Act, 2006", "2006-10-02")

        # 2. Sections
        self.add_node("SEC_115BAC", "SECTION", "Section 115BAC: Tax on income of individuals and HUF", "2020-04-01")
        self.add_node("SEC_112A", "SECTION", "Section 112A: Tax on long-term capital gains in certain cases", "2018-04-01")
        self.add_node("SEC_43B", "SECTION", "Section 43B: Certain deductions to be only on actual payment", "1984-04-01")
        self.add_node("SEC_43B_H", "CLAUSE", "Clause (h) of Section 43B: Sums payable to micro or small enterprises", "2024-04-01")
        self.add_node("SEC_32", "SECTION", "Section 32: Depreciation on tangible and intangible assets", "1962-04-01")
        self.add_node("SEC_16_CGST", "SECTION", "Section 16: Eligibility and conditions for taking input tax credit", "2017-07-01")
        self.add_node("SEC_16_2_AA", "CLAUSE", "Section 16(2)(aa): ITC conditional upon supplier GSTR-1 furnishing", "2022-01-01")

        # 3. Rules & Notifications
        self.add_node("RULE_37BA", "RULE", "Rule 37BA: Credit for tax deducted at source for purposes of section 199", "2009-04-01")
        self.add_node("RULE_36_4", "RULE", "Rule 36(4) CGST Rules: Restrictions on ITC claims", "2019-10-09")

        # 4. Judicial Precedents
        self.add_node("JUDGMENT_CHECKMATE", "JUDGMENT", "Checkmate Services P. Ltd. v. CIT [2022] 448 ITR 518 (SC)", "2022-10-12")
        self.add_node("JUDGMENT_ENGINEERING_ANALYSIS", "JUDGMENT", "Engineering Analysis Centre of Excellence v. CIT (SC 2021)", "2021-03-02")

        # Edges
        self.add_edge("ACT_FA_2024", "SEC_115BAC", "AMENDED_BY", "2024-07-23", "Increased standard deduction to ₹75,000")
        self.add_edge("ACT_FA_2024", "SEC_112A", "AMENDED_BY", "2024-07-23", "Increased threshold to ₹1.25L and rate to 12.5%")
        self.add_edge("SEC_43B_H", "ACT_MSMED_2006", "REFERENCES", "2024-04-01", "MSMED Act Section 15 payment limit")
        self.add_edge("SEC_16_2_AA", "SEC_16_CGST", "PART_OF", "2022-01-01", "Inserted via Finance Act, 2021 w.e.f 01-01-2022")
        self.add_edge("JUDGMENT_CHECKMATE", "SEC_43B", "INTERPRETED_BY", "2022-10-12", "Section 43B does not override Section 36(1)(va)")

    def get_temporal_view(self, target_fy: str) -> List[Dict[str, Any]]:
        """
        Returns active statutory nodes for a specified Financial Year (e.g., '2024-25').
        Ensures laws with future effective dates (e.g. FY 2026-27) are excluded.
        """
        year_end = f"20{target_fy.split('-')[1]}-03-31" if "-" in target_fy else f"{target_fy}-03-31"
        active_nodes = []
        for node_id, node in self.nodes.items():
            if node["effective_from"] <= year_end:
                if not node["effective_until"] or node["effective_until"] >= f"20{target_fy.split('-')[0]}-04-01":
                    active_nodes.append(node)
        return active_nodes

    def get_related_provisions(self, node_id: str) -> List[Dict[str, Any]]:
        related = []
        for edge in self.edges:
            if edge["source"] == node_id:
                related.append({"related_node": self.nodes.get(edge["target"]), "relationship": edge["relationship"], "citation": edge["citation"]})
            elif edge["target"] == node_id:
                related.append({"related_node": self.nodes.get(edge["source"]), "relationship": f"INVERSE_{edge['relationship']}", "citation": edge["citation"]})
        return related
