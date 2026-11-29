# TaxOS Deterministic Rules Engine Specification

## 1. Core Principle

**No LLM arithmetic is permitted in TaxOS.**  
All tax calculations, slab determinations, surcharge computations, marginal relief evaluations, and cess additions are implemented in pure, audited Python code under `backend/app/services/computation/`.

---

## 2. Income Tax Slabs: Section 115BAC (Finance (No. 2) Act 2024)

Applicable for **Financial Year 2024-25 (Assessment Year 2025-26)**:

| Income Slab Range (₹) | Tax Rate (%) |
|---|---|
| ₹0 to ₹3,00,000 | Nil |
| ₹3,00,001 to ₹7,00,000 | 5% |
| ₹7,00,001 to ₹10,00,000 | 10% |
| ₹10,00,001 to ₹12,00,000 | 15% |
| ₹12,00,001 to ₹15,00,000 | 20% |
| Above ₹15,00,000 | 30% |

### Key Provisions Implemented:
- **Standard Deduction (Salaried)**: Increased to **₹75,000** under Section 16(ia).
- **Rebate under Section 87A**: Tax rebate up to ₹25,000 for total income up to **₹7,00,000** (effective tax payable is zero up to ₹7.75 Lakhs for salaried individuals).
- **Marginal Relief on 87A**: Assessees with income marginally above ₹7,00,000 pay tax limited to the excess of income over ₹7,00,000.
- **Health & Education Cess**: **4%** on aggregate of income tax and surcharge.

---

## 3. Capital Gains Taxation (Post-23 July 2024 Rates)

Under amendments introduced by the Finance (No. 2) Act, 2024:

1. **Short-Term Capital Gains u/s 111A (Listed Equity / Units)**:
   - Before 23-Jul-2024: **15%**
   - On or after 23-Jul-2024: **20%**

2. **Long-Term Capital Gains u/s 112A (Listed Equity / Units)**:
   - Before 23-Jul-2024: **10%** (Exemption threshold ₹1,00,000)
   - On or after 23-Jul-2024: **12.5%** (Exemption threshold increased to **₹1,25,000**)

3. **Unlisted Shares & Immovable Property (LTCG u/s 112)**:
   - Taxable at **12.5%** without indexation (with indexation grandfathering option for pre-2001/pre-July 2024 acquisitions of land & buildings for resident individuals/HUFs).

---

## 4. Surcharge Slabs with Marginal Relief

| Total Income Range (₹) | Surcharge Rate (%) |
|---|---|
| Up to ₹50,00,000 | Nil |
| ₹50,00,001 to ₹1,00,00,000 | 10% |
| ₹1,00,00,001 to ₹2,00,00,000 | 15% |
| Above ₹2,00,00,000 (New Regime Cap) | 25% |

**Marginal Relief Formula**:
$$\text{Tax Payable} \le \text{Tax on Threshold} + (\text{Income} - \text{Threshold})$$
Where the calculated tax and surcharge exceeds this limit, relief is granted automatically.
