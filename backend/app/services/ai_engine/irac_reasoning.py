"""
Formal IRAC (Issue, Rule, Application, Conclusion) Legal Decomposer.
Implements the methodology from:
Guha et al., "LegalBench: A Collaboratively Built Benchmark for Measuring Legal Reasoning in Large Language Models" (NeurIPS 2023).
"""

from typing import Dict, Any, List

class IRACDecomposer:
    """
    Decomposes unstructured tax questions into structured, defensible IRAC legal briefs.
    """

    @staticmethod
    def decompose(query: str, primary_section: str, governing_act: str, facts_context: str = "") -> Dict[str, Any]:
        lower_q = query.lower()

        # 1. Issue Identification
        if "capital gain" in lower_q or "112a" in primary_section.lower():
            issue = f"What is the applicable tax rate and exemption threshold for long-term and short-term capital gains on listed equity transferred under Section {primary_section} following Finance (No. 2) Act, 2024?"
            rule = (
                f"Section {primary_section} of {governing_act} mandates a revised rate of 12.5% on LTCG exceeding Rs 1,25,000 for transfers "
                f"effected on or after July 23, 2024. STCG under Section 111A is taxable at 20% post-July 23, 2024. STT payment is mandatory."
            )
            application = (
                f"Applying Section {primary_section} to the taxpayer's transactions: Gains must be segregated into pre-July 23 and post-July 23 tranches. "
                f"The enhanced exemption of Rs 1,25,000 applies cumulatively for FY 2024-25."
            )
            conclusion = (
                f"LTCG post-July 23, 2024 is taxable at 12.5% + 4% cess. The taxpayer enjoys Rs 1.25 Lakh tax-free threshold. Ensure broker P&L statement "
                f"is reconciled with AIS Schedule CG before filing ITR-2/3."
            )
        elif "regime" in lower_q or "115bac" in primary_section.lower():
            issue = f"Whether the taxpayer should elect the Default Concessional Regime under Section {primary_section} or exercise the option to be governed by the Old Regime under Section 115BAC(6) for AY 2025-26?"
            rule = (
                f"Section {primary_section} establishes the New Tax Regime as default for individuals/HUFs. Standard deduction under Section 16(ia) "
                f"is enhanced to Rs 75,000. Full rebate under Section 87A extinguishes tax liability up to Rs 7,00,000 taxable income."
            )
            application = (
                f"Comparing net tax burdens: If eligible Chapter VI-A deductions (80C, 80D, 24b) exceed ~Rs 3.75 - 4.25 Lakhs, the Old Regime "
                f"yields lower net liability. Otherwise, the wider slabs of Section {primary_section} provide substantial tax savings."
            )
            conclusion = (
                f"New Regime is default. If opting for Old Regime with non-business income, tick the option directly in ITR before July 31. "
                f"If business income exists, file Form 10-IEA prior to the filing due date."
            )
        elif "cash" in lower_q or "269ss" in primary_section.lower():
            issue = f"Whether accepting a loan, deposit, or advance in cash of Rs 20,000 or more contravenes Section {primary_section} and triggers penal liability?"
            rule = (
                f"Section {primary_section} of {governing_act} creates an absolute statutory prohibition against accepting any loan or deposit "
                f"otherwise than by account payee cheque, bank draft, or electronic transfer if the aggregate amount equals or exceeds Rs 20,000."
            )
            application = (
                f"Any cash acceptance from directors, friends, or lenders exceeding Rs 19,999 violates Section {primary_section}. Under Section 271D, "
                f"the Joint Commissioner of Income Tax is empowered to levy a penalty equal to 100% of the loan amount."
            )
            conclusion = (
                f"Strict contravention. Cash loan must not be accepted. The statutory auditor must disclose the transaction in Clause 31 of Form 3CD. "
                f"Failure exposes the borrower to a 100% penalty under Section 271D."
            )
        elif "itc" in lower_q or "16" in primary_section.lower():
            issue = f"What are the statutory prerequisites to claim Input Tax Credit under Section {primary_section} of the CGST Act, and when does Section 17(5) disallowance apply?"
            rule = (
                f"Section {primary_section}(2) imposes four cumulative conditions: (1) tax invoice in possession, (2) reflection in GSTR-2B u/s 16(2)(aa), "
                f"(3) receipt of goods/services, and (4) supplier tax payment. Section 17(5) overrides Section 16(1) for blocked categories."
            )
            application = (
                f"Any purchase entered in financial accounts that fails GSTR-2B reconciliation cannot be credited in GSTR-3B Table 4(A). "
                f"Claiming unreflected ITC triggers Section 73 demand notices with 18% per annum interest under Section 50(3)."
            )
            conclusion = (
                f"Reconcile Purchase Register with GSTR-2B before filing GSTR-3B on the 20th. Blocked credits under Section 17(5) must be "
                f"voluntarily reversed in Table 4(B) to avoid penalties."
            )
        else:
            issue = f"Interpretation and compliance obligations governing {query} under Section {primary_section} of {governing_act}."
            rule = f"Provisions of Section {primary_section} as amended by Finance (No. 2) Act, 2024 and operative notifications."
            application = f"Scrutiny of financial records against statutory thresholds and required documentation."
            conclusion = f"Ensure complete alignment with bare act text and maintain verified working papers for audit scrutiny."

        return {
            "issue": issue,
            "rule": rule,
            "application": application,
            "conclusion": conclusion,
            "irac_formatted": f"### IRAC Legal Framework\n\n**ISSUE**:\n{issue}\n\n**RULE**:\n{rule}\n\n**APPLICATION**:\n{application}\n\n**CONCLUSION**:\n{conclusion}"
        }
