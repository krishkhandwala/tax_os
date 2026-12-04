"""
TaxOS Advanced Temporal Statutory Knowledge Graph (GraphRAG + HippoRAG + KùzuDB Cypher)
Integrates:
1. NetworkX DiGraph for HippoRAG Personalized PageRank (PPR), Louvain Community Detection,
   Betweenness Centrality, and multi-hop shortest-path reasoning.
2. KùzuDB embedded persistent Graph Database with real OpenCypher query execution.
3. Optional External Neo4j AuraDB / Bolt synchronization via NEO4J_URI.
4. Semantic TF-IDF + Character N-Gram Cosine Similarity for zero-rule seed discovery.
"""

from typing import Dict, List, Any, Optional, Set, Tuple
from collections import deque
import math
import re
import networkx as nx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.knowledge_graph.kuzu_store import KuzuGraphStore
from backend.knowledge_graph.neo4j_connector import ExternalNeo4jConnector
from backend.knowledge_graph.hydradb_connector import HydraDBConnector


class TemporalKnowledgeGraph:
    """
    Production multi-engine Knowledge Graph for Indian Taxation:
    - Real Graph DB persistence & OpenCypher via KùzuDB (and optional Neo4j)
    - HippoRAG Personalized PageRank multi-hop associative retrieval
    - Microsoft GraphRAG Louvain community clustering & thematic summaries
    - Strict temporal filtering by Financial Year (e.g. FY 2024-25 vs FY 2023-24)
    """

    def __init__(self, enable_kuzu: bool = True):
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.edges: List[Dict[str, Any]] = []
        self.nx_graph: nx.DiGraph = nx.DiGraph()
        self.communities: Dict[int, Dict[str, Any]] = {}
        self._node_id_order: List[str] = []
        self._vectorizer: Optional[TfidfVectorizer] = None
        self._node_matrix = None

        self.kuzu_store: Optional[KuzuGraphStore] = None
        self.neo4j_connector = ExternalNeo4jConnector()
        self.hydradb_connector = HydraDBConnector()

        self._initialize_statutory_corpus()
        self._build_analytics_and_vectors()

        if enable_kuzu:
            try:
                self.kuzu_store = KuzuGraphStore()
                self.kuzu_store.sync_from_graph(self.nodes, self.edges)
            except Exception as e:
                print(f"[TemporalKnowledgeGraph] KuzuDB initialization note: {e}")

        if self.neo4j_connector.connected:
            self.neo4j_connector.sync_graph(self.nodes, self.edges)

    def add_node(
        self,
        node_id: str,
        node_type: str,
        title: str,
        effective_from: str,
        effective_until: Optional[str] = None,
        authority: str = "Parliament of India",
        precedence_rank: int = 2,  # 1: SC Judgment, 2: Bare Act, 3: High Court, 4: Rules, 5: Circular
        description: str = "",
        metadata: Optional[Dict[str, Any]] = None
    ):
        node_obj = {
            "node_id": node_id,
            "type": node_type,
            "title": title,
            "effective_from": effective_from,
            "effective_until": effective_until,
            "authority": authority,
            "precedence_rank": precedence_rank,
            "description": description,
            "metadata": metadata or {},
            "community_id": 0,
            "pagerank": 0.0,
            "betweenness": 0.0
        }
        self.nodes[node_id] = node_obj
        self.nx_graph.add_node(node_id, **node_obj)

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
        self.nx_graph.add_edge(source_id, target_id, **edge_data)

    def _initialize_statutory_corpus(self):
        # ======================================================================
        # 1. PRIMARY STATUTES & FINANCE ACTS
        # ======================================================================
        self.add_node("ACT_ITA_1961", "ACT", "Income-tax Act, 1961", "1962-04-01",
                      description="Primary direct taxation statute of India governing income tax on individuals, HUFs, firms, and corporates.")
        self.add_node("ACT_FA_2024", "FINANCE_ACT", "Finance (No. 2) Act, 2024", "2024-07-23",
                      description="Enacted major AY 2025-26 reforms: 115BAC slabs, ₹75k standard deduction, 112A @ 12.5% (₹1.25L limit), 111A @ 20%, indexation removal with grandfathering.")
        self.add_node("ACT_FA_2023", "FINANCE_ACT", "Finance Act, 2023", "2023-04-01",
                      description="Introduced Section 43B(h) for MSME payments, made Section 115BAC the default regime, raised 87A new regime rebate to ₹7L.")
        self.add_node("ACT_CGST_2017", "ACT", "Central Goods and Services Tax Act, 2017", "2017-07-01",
                      description="Primary indirect tax statute governing levy, collection, Input Tax Credit (ITC), RCM, and GST returns across India.")
        self.add_node("ACT_MSMED_2006", "ACT", "Micro, Small and Medium Enterprises Development Act, 2006", "2006-10-02",
                      description="Statute protecting Micro and Small Enterprises, defining 15/45-day buyer payment mandates under Section 15.")

        # ======================================================================
        # 2. PERSONAL INCOME TAX & REGIME PROVISIONS
        # ======================================================================
        self.add_node("SEC_115BAC", "SECTION", "Section 115BAC: Default Concessional Tax Regime (Individuals/HUF)", "2020-04-01",
                      description="Default regime u/s 115BAC(1A) for AY 2025-26: 0-3L Nil, 3-7L 5%, 7-10L 10%, 10-12L 15%, 12-15L 20%, >15L 30%. Standard deduction ₹75,000. Disallows most Chapter VI-A deductions except 80CCD(2) & 80CCH(2).")
        self.add_node("SEC_16_IA", "SUBSECTION", "Section 16(ia): Standard Deduction on Salary Income", "2018-04-01",
                      description="Allows flat standard deduction from salary: ₹75,000 under Section 115BAC New Regime (effective AY 2025-26 via Finance (No. 2) Act 2024) and ₹50,000 under Old Tax Regime.")
        self.add_node("SEC_87A", "SECTION", "Section 87A: Rebate of Income-Tax for Resident Individuals", "2013-04-01",
                      description="Provides tax rebate up to ₹25,000 for total income <= ₹7,00,000 under New Regime (with marginal relief), or up to ₹12,500 for total income <= ₹5,00,000 under Old Regime. Not available against LTCG u/s 112A.")
        self.add_node("SEC_10_13A", "SUBSECTION", "Section 10(13A): House Rent Allowance (HRA) Exemption", "1962-04-01",
                      description="Exempts HRA in Old Regime to least of: actual HRA, rent paid minus 10% of salary, or 50% (metro) / 40% (non-metro) of salary. Not allowed under Section 115BAC.")
        self.add_node("SEC_24B", "SUBSECTION", "Section 24(b): Deduction of Interest on Housing Loan", "1962-04-01",
                      description="Allows interest deduction up to ₹2,00,000 on self-occupied property in Old Regime; unlimited interest set-off for let-out property (loss set-off capped at ₹2L against other heads in Old Regime; no self-occupied deduction in New Regime).")
        self.add_node("SEC_80C", "SECTION", "Section 80C & 80CCE: Savings & Investment Deductions", "2005-04-01",
                      description="Allows deduction up to ₹1,50,000 under Old Regime for PPF, ELSS, EPF, LIC, home loan principal, tuition fees. Aggregated ceiling u/s 80CCE. Disallowed in Section 115BAC.")
        self.add_node("SEC_80CCD_1B", "SUBSECTION", "Section 80CCD(1B): Exclusive NPS Tier-1 Deduction", "2015-04-01",
                      description="Provides exclusive additional deduction of ₹50,000 for voluntary NPS Tier-1 contributions over and above ₹1.5L 80CCE cap under Old Regime.")
        self.add_node("SEC_80CCD_2", "SUBSECTION", "Section 80CCD(2): Employer Contribution to NPS", "2004-04-01",
                      description="Allowed under BOTH Old and New Regime! Finance (No. 2) Act 2024 raised private-sector employer NPS deduction limit from 10% to 14% of salary under New Regime (115BAC).")
        self.add_node("SEC_80D", "SECTION", "Section 80D: Health Insurance Premium Deduction", "1986-04-01",
                      description="Deduction under Old Regime: ₹25,000 for self/family (+₹25,000 for parents; ₹50,000 if senior citizen). Includes ₹5,000 preventive health checkup sub-limit.")

        # ======================================================================
        # 3. CAPITAL GAINS (POST-FINANCE (NO. 2) ACT, 2024)
        # ======================================================================
        self.add_node("SEC_112A", "SECTION", "Section 112A: LTCG on Listed Equity Shares & Equity Mutual Funds", "2018-04-01",
                      description="For transfers on or after 23-July-2024: LTCG exceeding ₹1,25,000 per FY taxed at 12.5% (prior to 23-Jul-2024: 10% above ₹1,00,000). Holding period > 12 months. STT must be paid.")
        self.add_node("SEC_111A", "SECTION", "Section 111A: STCG on Listed Equity Shares (STT Paid)", "2004-10-01",
                      description="For transfers on or after 23-July-2024: STCG on listed equity/equity-oriented funds taxed at 20% (increased from 15%). Holding period <= 12 months.")
        self.add_node("SEC_112", "SECTION", "Section 112: LTCG on Immovable Property, Unlisted Shares & Other Assets", "1992-04-01",
                      description="Post 23-July-2024: Flat 12.5% without indexation. Resident individuals/HUFs selling land/building acquired before 23-Jul-2024 get grandfathering option: lower of 12.5% without indexation or 20% with indexation.")
        self.add_node("SEC_54", "SECTION", "Section 54: Capital Gains Exemption on Residential House Reinvestment", "1962-04-01",
                      description="Exempts LTCG from sale of residential house if reinvested in one residential house in India (or two once in a lifetime if gain <= ₹2 Cr), capped at ₹10 Crore reinvestment.")
        self.add_node("SEC_54F", "SECTION", "Section 54F: LTCG Exemption on Sale of Any Long-Term Asset (Non-House)", "1983-04-01",
                      description="Proportionate LTCG exemption when net sale consideration from shares/land/gold is reinvested in a residential house in India, capped at ₹10 Crore, provided assessee owns <= 1 house on transfer date.")

        # ======================================================================
        # 4. CORPORATE TAX, PGBP, DEPRECIATION & DISALLOWANCES
        # ======================================================================
        self.add_node("SEC_115BAA", "SECTION", "Section 115BAA: Concessional 22% Domestic Corporate Tax Regime", "2019-04-01",
                      description="Irrevocable domestic company option: 22% base rate + 10% surcharge + 4% cess = 25.168% effective rate. Exempt from MAT (115JB). Must forgo additional depreciation u/s 32(1)(iia) and Chapter VI-A (except 80JJAA/80M).")
        self.add_node("SEC_32", "SECTION", "Section 32(1)(ii): Depreciation on Tangible & Intangible Business Assets", "1962-04-01",
                      description="Block-of-assets WDV depreciation: Plant & Machinery 15%, Computers/Software 40%, Buildings 10%, Intangibles 25%. 2nd Proviso restricts depreciation to 50% if asset put to use < 180 days in acquisition year.")
        self.add_node("SEC_32_1_IIA", "SUBSECTION", "Section 32(1)(iia): Additional 20% Manufacturing Depreciation", "2003-04-01",
                      description="Allows 20% extra first-year depreciation on new plant & machinery acquired by manufacturing/power generation entities (10% if put to use < 180 days, balance 10% next year). Unavailable under 115BAA/115BAC.")
        self.add_node("SEC_37_1", "SUBSECTION", "Section 37(1): General Business Expenditure Deductibility", "1962-04-01",
                      description="Allows revenue expenditure laid out wholly and exclusively for business/profession. Excludes capital expenditure, personal expenses, CSR (Explanation 2), and penalties/illegal payments (Explanation 1 & 3).")
        self.add_node("SEC_43B", "SECTION", "Section 43B: Certain Deductions Allowed Only on Actual Payment", "1984-04-01",
                      description="Statutory taxes, employer PF/ESI, bonus, bank interest, leave encashment allowed on payment basis up to Section 139(1) ITR due date — EXCEPT clause (h) MSME dues.")
        self.add_node("SEC_43B_H", "CLAUSE", "Section 43B(h): Mandatory Payment Timeline for Micro & Small Enterprises", "2024-04-01",
                      description="Disallows unpaid dues to registered Micro or Small enterprises (manufacturers/service providers) outstanding beyond Section 15 MSMED Act limit (max 45 days with agreement / 15 days without) as of 31st March. ITR due-date proviso does NOT apply.")
        self.add_node("SEC_15_MSMED", "SECTION", "Section 15 MSMED Act, 2006: Buyer Payment Liability Timeline", "2006-10-02",
                      description="Mandates buyer pay Micro/Small supplier by agreed date (strictly capped at 45 days from acceptance/deemed acceptance) or within 15 days if no written agreement exists.")
        self.add_node("SEC_36_1_VA", "SUBSECTION", "Section 36(1)(va): Employee PF / ESI Contribution Deposit Rule", "1988-04-01",
                      description="Employee contributions deducted from salary are deemed income u/s 2(24)(x) and allowed ONLY if deposited on or before the statutory due date of the respective PF/ESI Act (15th of next month).")
        self.add_node("SEC_40A_IA", "CLAUSE", "Section 40(a)(ia): 30% Expense Disallowance for Resident TDS Default", "2005-04-01",
                      description="Disallows 30% of any sum payable to a resident if TDS required under Chapter XVII-B was not deducted during FY or not deposited by Section 139(1) ITR due date.")
        self.add_node("SEC_40A_3", "SUBSECTION", "Section 40A(3): Cash Expenditure Disallowance (> ₹10,000/day)", "1969-04-01",
                      description="100% disallowance of business expenditure paid in cash exceeding ₹10,000 to a single person in a single day (₹35,000 for goods carriage transport operators), subject to Rule 6DD exceptions.")
        self.add_node("SEC_44AD", "SECTION", "Section 44AD: Presumptive Taxation for Eligible Businesses", "2010-04-01",
                      description="Resident individuals/HUFs/firms with turnover <= ₹2 Cr (or ₹3 Cr if cash receipts <= 5%) can declare 6% (digital) / 8% (cash) presumptive profit without maintaining books u/s 44AA.")
        self.add_node("SEC_44ADA", "SECTION", "Section 44ADA: Presumptive Taxation for Professionals", "2016-04-01",
                      description="Specified professionals (CA, doctors, engineers, legal, tech consultants) with gross receipts <= ₹50L (or ₹75L if cash <= 5%) can declare 50% presumptive profit.")
        self.add_node("SEC_44AB", "SECTION", "Section 44AB: Mandatory Tax Audit (Form 3CA/3CB-3CD)", "1985-04-01",
                      description="Tax audit mandatory if business turnover > ₹1 Cr (or > ₹10 Cr if cash receipts & payments <= 5%), or professional gross receipts > ₹50 Lakh. Non-compliance attracts 0.5% turnover penalty u/s 271B (max ₹1.5L).")

        # ======================================================================
        # 5. TDS, TCS & CASH COMPLIANCE PROVISIONS
        # ======================================================================
        self.add_node("SEC_194C", "SECTION", "Section 194C: TDS on Contractor & Sub-Contractor Payments", "1972-04-01",
                      description="TDS @ 1% (Individual/HUF) or 2% (Company/Firm) on works contracts exceeding ₹30,000 single invoice or ₹1,00,000 aggregate per FY.")
        self.add_node("SEC_194I", "SECTION", "Section 194-I: TDS on Commercial Rent", "1994-06-01",
                      description="TDS on rent exceeding ₹2,40,000/FY: 2% for plant/machinery/equipment; 10% for land, building, or furniture.")
        self.add_node("SEC_194J", "SECTION", "Section 194J: TDS on Professional & Technical Services", "1995-07-01",
                      description="TDS @ 10% on professional fees (legal, advocate, law firm, corporate retainer, audit, consultancy, architecture), royalty, director sitting fees (no threshold for directors); 2% on Fees for Technical Services (FTS) & call centres. General threshold ₹30,000/FY.")
        self.add_node("SEC_194Q", "SECTION", "Section 194Q: TDS on Purchase of Goods (> ₹50 Lakh)", "2021-07-01",
                      description="Buyer with prior FY turnover > ₹10 Cr must deduct 0.1% TDS on resident goods purchases exceeding ₹50 Lakh in current FY. Overrides TCS u/s 206C(1H).")
        self.add_node("SEC_195", "SECTION", "Section 195: Withholding Tax on Payments to Non-Residents", "1962-04-01",
                      description="Requires TDS at rates in force or beneficial DTAA rate on any sum chargeable to tax in India paid to a non-resident (royalties, FTS, capital gains). Form 15CA/15CB required.")
        self.add_node("SEC_199", "SECTION", "Section 199 & Rule 37BA: Credit for Tax Deducted at Source (Form 26AS/AIS)", "1962-04-01",
                      description="Grants credit for TDS reflected in Form 26AS / TRACES in the assessment year in which corresponding income is assessable.")
        self.add_node("SEC_206AA", "SECTION", "Section 206AA: Higher 20% TDS Rate for Missing PAN", "2010-04-01",
                      description="Mandates TDS at higher of statutory rate, rate in force, or 20% if payee fails to furnish valid PAN (5% in case of Section 194Q/194O).")
        self.add_node("SEC_269SS", "SECTION", "Section 269SS & 269T: Prohibition of Cash Loans & Repayments (>= ₹20,000)", "1984-07-01",
                      description="Prohibits accepting or repaying loans/deposits/property advances >= ₹20,000 in cash. Violators face 100% penalty equal to loan amount under Section 271D / 271E.")
        self.add_node("SEC_68", "SECTION", "Section 68: Unexplained Cash Credits & Share Capital", "1962-04-01",
                      description="Unexplained credits in books taxed at flat 60% + 25% surcharge + 4% cess (78% effective) u/s 115BBE. Assessee must prove identity, creditworthiness, and genuineness.")
        self.add_node("SEC_14A", "SECTION", "Section 14A r.w. Rule 8D: Disallowance of Expense on Exempt Income", "2001-04-01",
                      description="Disallows expenditure incurred in relation to exempt income. Finance Act 2022 inserted explanation; however judicial rulings cap disallowance to actual exempt income earned.")
        self.add_node("SEC_234A_B_C", "SECTION", "Sections 234A, 234B, 234C & 234F: Statutory Interest & Late Filing Fees", "1989-04-01",
                      description="1% simple interest/month for late ITR (234A), advance tax shortfall < 90% (234B), installment deferment (234C: 15%/45%/75%/100%), plus ₹5,000 late fee (234F).")

        # ======================================================================
        # 6. GST (CGST ACT, 2017) PROVISIONS
        # ======================================================================
        self.add_node("SEC_16_CGST", "SECTION", "Section 16 CGST Act: Eligibility & Conditions for Input Tax Credit", "2017-07-01",
                      description="Sets statutory conditions for availing ITC: valid tax invoice, receipt of goods/services, GSTR-2B reflection, actual tax payment to government, GSTR-3B filing, and 180-day supplier payment rule.")
        self.add_node("SEC_16_2_AA", "CLAUSE", "Section 16(2)(aa) CGST: Mandatory GSTR-2B Matching", "2022-01-01",
                      description="Blocks ITC completely unless supplier furnishes invoice in GSTR-1/IFF u/s 37 and it auto-populates in recipient Form GSTR-2B u/s 38. No provisional credit allowed.")
        self.add_node("SEC_16_4", "SUBSECTION", "Section 16(4) CGST: Hard Cutoff Deadline for Claiming ITC", "2017-07-01",
                      description="ITC for any FY invoice cannot be claimed after 30th November of the following financial year or filing of annual return GSTR-9, whichever is earlier.")
        self.add_node("SEC_17_5", "SUBSECTION", "Section 17(5) CGST: Blocked Input Tax Credits", "2017-07-01",
                      description="Disallows ITC on passenger motor vehicles (<=13 seats), food/beverages/catering, club memberships, health insurance, free samples/gifts, and self-constructed immovable property (other than plant & machinery).")
        self.add_node("SEC_9_3_RCM", "SUBSECTION", "Section 9(3) CGST: Reverse Charge Mechanism (RCM)", "2017-07-01",
                      description="Recipient must pay GST in cash via Electronic Cash Ledger on notified services: advocate/legal fees, GTA freight, non-executive director fees, sponsorship, and import of services (IGST).")
        self.add_node("SEC_37_38_CGST", "SECTION", "Sections 37 & 38 CGST: GSTR-1 Outward Supplies & GSTR-2B Statement", "2017-07-01",
                      description="Supplier furnishes outward invoices in GSTR-1 (11th of next month) u/s 37; portal generates static ITC statement GSTR-2B u/s 38.")
        self.add_node("SEC_50_73_74", "SECTION", "Sections 50, 73 & 74 CGST: GST Interest (18%) & Adjudication Penalties", "2017-07-01",
                      description="18% p.a. interest u/s 50 on delayed cash tax or wrongly availed & utilized ITC; demand & penalty u/s 73 (non-fraud, 10%) or s.74 (fraud/suppression, 100%).")

        # ======================================================================
        # 7. LANDMARK SUPREME COURT JUDGMENTS & OFFICIAL CIRCULARS (Rank 1 & 5)
        # ======================================================================
        self.add_node("JUDGMENT_CHECKMATE", "JUDGMENT", "Checkmate Services P. Ltd. v. CIT [2022] 448 ITR 518 (SC)", "2022-10-12",
                      authority="Supreme Court of India", precedence_rank=1,
                      description="Binding SC precedent: Employee PF/ESI contributions deposited after respective welfare act due dates are permanently disallowed u/s 36(1)(va); Section 43B ITR due-date relaxation does NOT apply.")
        self.add_node("JUDGMENT_ENG_ANALYSIS", "JUDGMENT", "Engineering Analysis Centre of Excellence v. CIT [2021] 432 ITR 471 (SC)", "2021-03-02",
                      authority="Supreme Court of India", precedence_rank=1,
                      description="Binding SC precedent: Payments by Indian end-users/resellers for off-the-shelf/shrink-wrap/SaaS software to foreign vendors are for a copyrighted article, NOT royalty u/s 195 or DTAA.")
        self.add_node("JUDGMENT_GODREJ_BOYCE", "JUDGMENT", "Godrej & Boyce Mfg. Co. Ltd. v. DCIT [2017] 394 ITR 449 (SC)", "2017-05-08",
                      authority="Supreme Court of India", precedence_rank=1,
                      description="Binding SC precedent: Assessing Officer must record objective dissatisfaction before invoking Rule 8D u/s 14A; disallowance must remain proportionate and cannot exceed exempt income.")
        self.add_node("JUDGMENT_LOVELY_EXPORTS", "JUDGMENT", "CIT v. Lovely Exports (P) Ltd. [2008] 216 CTR 195 (SC)", "2008-01-11",
                      authority="Supreme Court of India", precedence_rank=1,
                      description="Binding SC precedent: Once company establishes identity/PAN/banking channel of share applicants, department cannot add share capital u/s 68 in company's hands without proving round-tripping.")
        self.add_node("JUDGMENT_SAFARI_RETREATS", "JUDGMENT", "Chief Commissioner of CGST v. Safari Retreats Pvt. Ltd. (SC Oct 2024)", "2024-10-03",
                      authority="Supreme Court of India", precedence_rank=1,
                      description="Landmark 2024 SC GST ruling: Applying functionality test, commercial malls/buildings constructed for letting out may qualify as 'plant' under Section 17(5)(d) exception, unlocking blocked construction ITC.")
        self.add_node("CIRCULAR_MSME_TRADERS", "CIRCULAR", "Ministry of MSME OM No. 5/2(2)/2021-E/P Policy (Traders Exclusion)", "2021-07-02",
                      authority="Ministry of MSME", precedence_rank=5,
                      description="Clarifies wholesale and retail traders registered on Udyam are eligible ONLY for Priority Sector Lending (PSL) and are excluded from MSMED Chapter V delayed payment rules and Section 43B(h) disallowance.")
        self.add_node("RULE_37BA", "RULE", "Rule 37BA Income-tax Rules: TDS Credit Matching", "2009-04-01",
                      authority="CBDT", precedence_rank=4,
                      description="Prescribes manner of granting TDS credit in Form 26AS across assessment years when income is offered on accrual/percentage-completion basis.")
        self.add_node("NOTIF_13_2017_RCM", "CIRCULAR", "CBIC Notification No. 13/2017-Central Tax (Rate) — RCM Services", "2017-06-28",
                      authority="CBIC", precedence_rank=4,
                      description="Specifies exact list of services liable to GST Reverse Charge u/s 9(3): legal services by advocates, GTA transport, non-executive directors, sponsorship, government renting.")

        # ======================================================================
        # 8. MULTI-HOP DIRECTED LEGAL RELATIONSHIPS (60+ Edges)
        # ======================================================================
        edges_spec = [
            # Personal Tax & Budget 2024
            ("ACT_ITA_1961", "SEC_115BAC", "CONTAINS_SECTION", "2020-04-01", "Inserted via Finance Act 2020"),
            ("ACT_FA_2024", "SEC_115BAC", "AMENDED_BY", "2024-07-23", "Revised 2024-25 slabs & raised standard deduction to ₹75,000"),
            ("ACT_FA_2023", "SEC_115BAC", "AMENDED_BY", "2023-04-01", "Made Section 115BAC(1A) default tax regime"),
            ("SEC_115BAC", "SEC_16_IA", "INCORPORATES", "2024-07-23", "₹75,000 salary standard deduction in New Regime"),
            ("SEC_115BAC", "SEC_87A", "GOVERNS_REBATE", "2023-04-01", "Full rebate up to ₹7,00,000 taxable income"),
            ("SEC_115BAC", "SEC_80CCD_2", "ALLOWS_DEDUCTION", "2024-07-23", "Employer NPS deduction raised to 14% under New Regime"),
            ("SEC_115BAC", "SEC_80C", "EXCEPTS", "2020-04-01", "Chapter VI-A 80C deductions disallowed in New Regime"),
            ("SEC_115BAC", "SEC_10_13A", "EXCEPTS", "2020-04-01", "HRA exemption disallowed in New Regime"),
            ("SEC_115BAC", "SEC_24B", "EXCEPTS", "2020-04-01", "Self-occupied home loan interest disallowed in New Regime"),
            ("SEC_115BAC", "SEC_80D", "EXCEPTS", "2020-04-01", "Health insurance 80D disallowed in New Regime"),
            ("SEC_80C", "SEC_80CCD_1B", "EXTENDED_BY", "2015-04-01", "Additional ₹50,000 NPS shield above ₹1.5L 80CCE cap"),

            # Capital Gains
            ("ACT_ITA_1961", "SEC_112A", "CONTAINS_SECTION", "2018-04-01", "Equity LTCG provision"),
            ("ACT_FA_2024", "SEC_112A", "AMENDED_BY", "2024-07-23", "Raised rate 10% -> 12.5% and exemption ₹1L -> ₹1.25L"),
            ("ACT_FA_2024", "SEC_111A", "AMENDED_BY", "2024-07-23", "Raised equity STCG rate 15% -> 20%"),
            ("ACT_FA_2024", "SEC_112", "AMENDED_BY", "2024-07-23", "Flat 12.5% LTCG with pre-23-Jul-2024 property grandfathering"),
            ("SEC_112A", "SEC_87A", "RESTRICTS_REBATE", "2018-04-01", "Section 87A rebate cannot offset LTCG tax u/s 112A"),
            ("SEC_112", "SEC_54", "EXEMPTED_BY", "1962-04-01", "Residential property LTCG rollover exemption (cap ₹10 Cr)"),
            ("SEC_112A", "SEC_54F", "EXEMPTED_BY", "2018-04-01", "Listed equity LTCG rollover into residential house (cap ₹10 Cr)"),
            ("SEC_112", "SEC_54F", "EXEMPTED_BY", "1983-04-01", "Non-residential asset LTCG rollover into house"),

            # Corporate, PGBP, MSME & Depreciation
            ("ACT_ITA_1961", "SEC_115BAA", "CONTAINS_SECTION", "2019-04-01", "Concessional 22% domestic company tax"),
            ("SEC_115BAA", "SEC_32_1_IIA", "EXCEPTS", "2019-04-01", "Companies opting for 115BAA cannot claim 20% additional depreciation"),
            ("SEC_32", "SEC_32_1_IIA", "EXTENDED_BY", "2003-04-01", "20% additional depreciation for new manufacturing machinery"),
            ("ACT_FA_2023", "SEC_43B_H", "INSERTED_BY", "2024-04-01", "Inserted clause (h) effective AY 2024-25"),
            ("SEC_43B", "SEC_43B_H", "CONTAINS_CLAUSE", "2024-04-01", "MSME actual-payment disallowance clause"),
            ("SEC_43B_H", "SEC_15_MSMED", "REFERENCES", "2024-04-01", "Imports 15-day / 45-day payment deadline from MSMED Act"),
            ("SEC_15_MSMED", "ACT_MSMED_2006", "PART_OF", "2006-10-02", "Statutory parent act"),
            ("SEC_43B_H", "CIRCULAR_MSME_TRADERS", "EXCEPTED_BY", "2021-07-02", "Wholesale/retail traders excluded from 43B(h) disallowance"),
            ("SEC_43B", "JUDGMENT_CHECKMATE", "CONFLICT_RESOLVED_BY", "2022-10-12", "SC ruled Section 43B cannot override Section 36(1)(va)"),
            ("JUDGMENT_CHECKMATE", "SEC_36_1_VA", "INTERPRETS_BINDING", "2022-10-12", "Late employee PF/ESI permanently disallowed"),
            ("SEC_37_1", "SEC_40A_IA", "RESTRICTED_BY", "2005-04-01", "30% disallowance if resident TDS not deducted/paid"),
            ("SEC_37_1", "SEC_40A_3", "RESTRICTED_BY", "1969-04-01", "100% disallowance for cash expense > ₹10,000/day"),
            ("SEC_44AD", "SEC_44AB", "EXEMPTS_AUDIT", "2010-04-01", "Presumptive declarants exempt from tax audit u/s 44AB"),
            ("SEC_44ADA", "SEC_44AB", "EXEMPTS_AUDIT", "2016-04-01", "Presumptive professionals exempt from tax audit u/s 44AB"),
            ("SEC_14A", "JUDGMENT_GODREJ_BOYCE", "INTERPRETED_BY", "2017-05-08", "Objective dissatisfaction & exempt income cap"),
            ("SEC_68", "JUDGMENT_LOVELY_EXPORTS", "INTERPRETED_BY", "2008-01-11", "Onus discharged on proving investor PAN & bank channel"),

            # TDS & Cross-Border
            ("SEC_40A_IA", "SEC_194C", "ENFORCES_TDS", "2005-04-01", "Contractor TDS compliance"),
            ("SEC_40A_IA", "SEC_194I", "ENFORCES_TDS", "2005-04-01", "Commercial rent TDS compliance"),
            ("SEC_40A_IA", "SEC_194J", "ENFORCES_TDS", "2005-04-01", "Professional/technical fees TDS compliance"),
            ("SEC_40A_IA", "SEC_194Q", "ENFORCES_TDS", "2021-07-01", "Goods purchase > ₹50L TDS compliance"),
            ("SEC_194C", "SEC_206AA", "PENALIZED_BY", "2010-04-01", "20% TDS if contractor PAN missing"),
            ("SEC_194J", "SEC_206AA", "PENALIZED_BY", "2010-04-01", "20% TDS if professional PAN missing"),
            ("SEC_194I", "SEC_206AA", "PENALIZED_BY", "2010-04-01", "20% TDS if landlord PAN missing"),
            ("SEC_195", "JUDGMENT_ENG_ANALYSIS", "INTERPRETED_BY", "2021-03-02", "Foreign shrink-wrap/SaaS software is NOT royalty u/s 195"),
            ("SEC_199", "RULE_37BA", "IMPLEMENTED_BY", "2009-04-01", "26AS TDS credit allocation rules"),
            ("SEC_194J", "SEC_199", "CREDITED_VIA", "1995-07-01", "Deducted tax flows into payee Form 26AS"),
            ("SEC_194C", "SEC_199", "CREDITED_VIA", "1972-04-01", "Deducted tax flows into payee Form 26AS"),
            ("ACT_ITA_1961", "SEC_269SS", "CONTAINS_SECTION", "1984-07-01", "Cash loan 100% penalty provisions"),
            ("ACT_ITA_1961", "SEC_234A_B_C", "CONTAINS_SECTION", "1989-04-01", "Advance tax & late filing interest"),

            # GST Network
            ("ACT_CGST_2017", "SEC_16_CGST", "CONTAINS_SECTION", "2017-07-01", "Core ITC eligibility section"),
            ("SEC_16_CGST", "SEC_16_2_AA", "RESTRICTED_BY", "2022-01-01", "Mandatory GSTR-2B matching condition"),
            ("SEC_16_2_AA", "SEC_37_38_CGST", "DEPENDS_ON", "2022-01-01", "Requires supplier GSTR-1 filing and GSTR-2B generation"),
            ("SEC_16_CGST", "SEC_16_4", "TIME_BOUND_BY", "2017-07-01", "30th November hard statutory cutoff"),
            ("SEC_16_CGST", "SEC_17_5", "BLOCKED_BY", "2017-07-01", "Negative list of non-creditable supplies"),
            ("SEC_17_5", "JUDGMENT_SAFARI_RETREATS", "INTERPRETED_BY", "2024-10-03", "Functionality test for malls/buildings as 'plant' u/s 17(5)(d)"),
            ("SEC_16_2_AA", "SEC_50_73_74", "PENALIZED_BY", "2022-01-01", "18% interest & Section 73/74 demand on mismatched ITC"),
            ("ACT_CGST_2017", "SEC_9_3_RCM", "CONTAINS_SECTION", "2017-07-01", "Reverse Charge Mechanism levy"),
            ("SEC_9_3_RCM", "NOTIF_13_2017_RCM", "SPECIFIED_BY", "2017-06-28", "Legal fees, GTA, directors, sponsorship under RCM"),
            ("SEC_9_3_RCM", "SEC_16_CGST", "CREDITED_VIA", "2017-07-01", "Tax paid in cash under RCM eligible as ITC")
        ]

        for src, tgt, rel, eff, cit in edges_spec:
            self.add_edge(src, tgt, rel, eff, cit)

    def _build_analytics_and_vectors(self):
        """
        Runs real NetworkX graph analytics:
        - Global PageRank authority
        - Betweenness Centrality
        - Louvain Community Detection (Microsoft GraphRAG-style communities)
        - Semantic TF-IDF vector index over node texts
        """
        if len(self.nx_graph.nodes) == 0:
            return

        # 1. Global PageRank & Betweenness Centrality
        pr = nx.pagerank(self.nx_graph, alpha=0.85)
        bc = nx.betweenness_centrality(self.nx_graph)

        # 2. Community Detection (Louvain on undirected projection)
        undirected = self.nx_graph.to_undirected()
        try:
            comm_sets = nx.community.louvain_communities(undirected, seed=42)
        except Exception:
            comm_sets = list(nx.community.greedy_modularity_communities(undirected))

        self.communities = {}
        node_to_comm = {}
        for cid, members in enumerate(comm_sets):
            member_list = sorted(list(members))
            for m in member_list:
                node_to_comm[m] = cid
            # Identify hub node of the community by highest PageRank
            hub_id = max(member_list, key=lambda m: pr.get(m, 0.0))
            self.communities[cid] = {
                "community_id": cid,
                "hub_node": hub_id,
                "hub_title": self.nodes[hub_id]["title"],
                "size": len(member_list),
                "members": member_list,
                "summary": f"Legal cluster centered on {self.nodes[hub_id]['title']} encompassing {len(member_list)} connected statutory provisions."
            }

        for nid in self.nodes:
            self.nodes[nid]["pagerank"] = round(pr.get(nid, 0.0), 5)
            self.nodes[nid]["betweenness"] = round(bc.get(nid, 0.0), 5)
            self.nodes[nid]["community_id"] = node_to_comm.get(nid, 0)
            self.nx_graph.nodes[nid]["pagerank"] = self.nodes[nid]["pagerank"]
            self.nx_graph.nodes[nid]["betweenness"] = self.nodes[nid]["betweenness"]
            self.nx_graph.nodes[nid]["community_id"] = self.nodes[nid]["community_id"]

        # 3. Semantic Vector Index (Word + Character N-Gram TF-IDF for robust semantic matching)
        self._node_id_order = list(self.nodes.keys())
        corpus_docs = [
            f"{self.nodes[nid]['node_id']} {self.nodes[nid]['type']} {self.nodes[nid]['title']} {self.nodes[nid]['description']} {self.nodes[nid]['authority']}"
            for nid in self._node_id_order
        ]
        self._vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words=list(TfidfVectorizer(stop_words="english").get_stop_words()) + ["tax", "rate", "rates", "income", "indian", "india", "year", "2024", "2025", "2030"],
            sublinear_tf=True
        )
        self._node_matrix = self._vectorizer.fit_transform(corpus_docs)

    def _is_temporally_valid(self, node: Dict[str, Any], financial_year: str) -> bool:
        try:
            start_yr = int(financial_year.split("-")[0])
            end_suffix = financial_year.split("-")[1]
            end_yr = int(f"20{end_suffix}") if len(end_suffix) == 2 else int(end_suffix)
            fy_start = f"{start_yr}-04-01"
            fy_end = f"{end_yr}-03-31"
        except Exception:
            fy_start, fy_end = "2024-04-01", "2025-03-31"

        if node["effective_from"] > fy_end:
            return False
        if node.get("effective_until") and node["effective_until"] < fy_start:
            return False
        return True

    def semantic_seed_search(self, query: str, financial_year: str = "2024-25", top_k: int = 5) -> List[Tuple[str, float]]:
        """Finds top semantic seed nodes using TF-IDF cosine similarity + exact statutory ID boost."""
        if self._vectorizer is None or self._node_matrix is None:
            return []

        q_vec = self._vectorizer.transform([query])
        sims = cosine_similarity(q_vec, self._node_matrix).flatten()

        q_lower = query.lower()
        scored: List[Tuple[str, float]] = []
        for idx, nid in enumerate(self._node_id_order):
            node = self.nodes[nid]
            if not self._is_temporally_valid(node, financial_year):
                continue

            score = float(sims[idx])
            # Exact section number / case-name boost with strict word boundaries
            sec_tokens = re.findall(r"(?:section|sec|rule)\s+(\d+[a-z]{0,4}(?:\([a-z0-9]+\))*)", node["title"].lower())
            if any(re.search(rf"\b{re.escape(st)}\b", q_lower) for st in sec_tokens):
                score += 0.35
            if node["type"] == "JUDGMENT" and any(re.search(rf"\b{re.escape(w)}\b", q_lower) for w in node["title"].lower().split()[:2] if len(w) > 4):
                score += 0.40

            if score >= 0.075:
                scored.append((nid, round(score, 4)))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def hipporag_ppr_retrieve(
        self,
        query: str,
        financial_year: str = "2024-25",
        top_k: int = 6
    ) -> Dict[str, Any]:
        """
        HippoRAG-style Associative Retrieval via Personalized PageRank (PPR):
        1. Finds semantic seed nodes for the query.
        2. Runs Personalized PageRank on the undirected+directed legal graph seeded at those nodes.
        3. Extracts the induced multi-hop subgraph, active edges, communities, and Cypher traces.
        """
        seeds = self.semantic_seed_search(query, financial_year=financial_year, top_k=4)
        if not seeds:
            return {
                "seeds": [],
                "ranked_nodes": [],
                "subgraph_edges": [],
                "communities_hit": [],
                "reasoning_paths": [],
                "cypher_trace": None
            }

        # Filter graph to temporally valid nodes for the target FY
        valid_ids = [nid for nid, n in self.nodes.items() if self._is_temporally_valid(n, financial_year)]
        sub_nx = self.nx_graph.subgraph(valid_ids).to_undirected()

        # Personalization vector weighted by semantic relevance + constitutional precedence
        personalization = {nid: 0.0 for nid in sub_nx.nodes}
        for nid, sim_score in seeds:
            if nid in personalization:
                rank_boost = 1.3 if self.nodes[nid]["precedence_rank"] == 1 else 1.0
                personalization[nid] = sim_score * rank_boost

        total_p = sum(personalization.values())
        if total_p <= 0:
            return {"seeds": [], "ranked_nodes": [], "subgraph_edges": [], "communities_hit": [], "reasoning_paths": [], "cypher_trace": None}
        personalization = {k: v / total_p for k, v in personalization.items()}

        ppr_scores = nx.pagerank(sub_nx, alpha=0.65, personalization=personalization)
        top_nodes_sorted = sorted(ppr_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]

        selected_ids = [nid for nid, sc in top_nodes_sorted if sc > 0.02]
        selected_set = set(selected_ids)

        ranked_nodes = []
        communities_hit = set()
        for nid, ppr_val in top_nodes_sorted:
            if nid not in selected_set:
                continue
            n = self.nodes[nid]
            communities_hit.add(n["community_id"])
            ranked_nodes.append({
                "node_id": nid,
                "type": n["type"],
                "title": n["title"],
                "description": n["description"],
                "authority": n["authority"],
                "precedence_rank": n["precedence_rank"],
                "effective_from": n["effective_from"],
                "community_id": n["community_id"],
                "ppr_score": round(ppr_val, 4)
            })

        # Extract induced edges between top PPR nodes
        subgraph_edges = [
            e for e in self.edges
            if e["source"] in selected_set and e["target"] in selected_set
        ]

        # Extract concrete multi-hop shortest paths from primary seed to other top PPR nodes
        primary_seed = seeds[0][0]
        reasoning_paths = []
        for target_id in selected_ids[1:]:
            if nx.has_path(sub_nx, primary_seed, target_id):
                sp = nx.shortest_path(sub_nx, primary_seed, target_id)
                if 2 <= len(sp) <= 4:
                    reasoning_paths.append({
                        "path_ids": sp,
                        "path_nodes": [self.nodes[pid]["title"] for pid in sp],
                        "hops": len(sp) - 1,
                        "highest_authority": min(self.nodes[pid]["precedence_rank"] for pid in sp)
                    })

        # Real OpenCypher trace from KùzuDB
        cypher_trace = None
        if self.kuzu_store:
            try:
                end_suffix = financial_year.split("-")[1]
                year_end = f"20{end_suffix}-03-31" if len(end_suffix) == 2 else f"{end_suffix}-03-31"
                cypher_rows = self.kuzu_store.query_multihop_cypher(primary_seed, year_end, max_hops=2)
                cypher_trace = {
                    "engine": "KuzuDB OpenCypher",
                    "seed_node": primary_seed,
                    "matched_multihop_records": len(cypher_rows),
                    "sample": cypher_rows[:5]
                }
            except Exception as e:
                cypher_trace = {"engine": "KuzuDB OpenCypher", "error": str(e)}

        return {
            "seeds": [{"node_id": s[0], "similarity": s[1], "title": self.nodes[s[0]]["title"]} for s in seeds],
            "ranked_nodes": ranked_nodes,
            "subgraph_edges": subgraph_edges,
            "communities_hit": [self.communities[cid] for cid in communities_hit if cid in self.communities],
            "reasoning_paths": reasoning_paths,
            "cypher_trace": cypher_trace
        }

    def find_reasoning_paths(
        self,
        query: str,
        financial_year: str = "2024-25",
        max_hops: int = 3
    ) -> List[Dict[str, Any]]:
        """Backwards-compatible multi-hop path finder powered by HippoRAG Personalized PageRank."""
        ppr = self.hipporag_ppr_retrieve(query, financial_year=financial_year, top_k=6)
        paths = ppr.get("reasoning_paths", [])
        if paths:
            formatted = []
            for p in paths:
                pids = p["path_ids"]
                path_edges = [
                    e for e in self.edges
                    if (e["source"] in pids and e["target"] in pids)
                ]
                formatted.append({
                    "seed": pids[0],
                    "hops": p["hops"],
                    "path_nodes": p["path_nodes"],
                    "path_ids": pids,
                    "edges": path_edges,
                    "highest_authority": p["highest_authority"],
                    "statutory_citations": [self.nodes[pid]["title"] for pid in pids]
                })
            formatted.sort(key=lambda x: (x["highest_authority"], -x["hops"]))
            return formatted[:5]
        elif ppr.get("ranked_nodes"):
            top = ppr["ranked_nodes"][0]
            return [{
                "seed": top["node_id"],
                "hops": 1,
                "path_nodes": [top["title"]],
                "path_ids": [top["node_id"]],
                "edges": [],
                "highest_authority": top["precedence_rank"],
                "statutory_citations": [top["title"]]
            }]
        return []

    def add_dynamic_node_and_persist(
        self,
        node_id: str,
        node_type: str,
        title: str,
        effective_from: str,
        description: str,
        authority: str = "CBDT / CBIC",
        precedence_rank: int = 4,
        connect_to_id: Optional[str] = None,
        relationship: str = "AMENDED_BY",
        citation: str = ""
    ) -> Dict[str, Any]:
        """Dynamically expands the Knowledge Graph, recomputes communities/vectors, and persists to KùzuDB & Neo4j."""
        self.add_node(node_id, node_type, title, effective_from, authority=authority, precedence_rank=precedence_rank, description=description)
        if connect_to_id and connect_to_id in self.nodes:
            self.add_edge(node_id, connect_to_id, relationship, effective_from, citation)

        self._build_analytics_and_vectors()
        if self.kuzu_store:
            self.kuzu_store.sync_from_graph(self.nodes, self.edges)
        if self.neo4j_connector.connected:
            self.neo4j_connector.sync_graph(self.nodes, self.edges)

        return self.nodes[node_id]

    def get_engine_diagnostics(self) -> Dict[str, Any]:
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "total_communities": len(self.communities),
            "networkx_version": nx.__version__,
            "kuzu_db": self.kuzu_store.get_stats() if self.kuzu_store else {"enabled": False},
            "external_neo4j": self.neo4j_connector.get_status(),
            "hydradb": self.hydradb_connector.get_status(),
            "algorithms_active": [
                "HippoRAG Personalized PageRank (nx.pagerank)",
                "Microsoft GraphRAG Louvain Communities (nx.community.louvain_communities)",
                "Betweenness Centrality",
                "TF-IDF Subword Semantic Seed Retrieval",
                "KuzuDB Embedded OpenCypher Execution"
            ]
        }
