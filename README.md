# TaxOS: India's Intelligent Tax Research & Compliance Platform

> **TaxOS** is an enterprise-grade taxation operating system combining deterministic computation, tax law intelligence (Income-tax Act 1961 & 2025 transition, CGST/IGST), document extraction, GST reconciliation, tax audit risk analysis, and legislative amendment tracking.

---

## 🌟 Key Capabilities

1. **Deterministic Tax Computation Engine**
   - Income Tax FY 2024-25 & FY 2025-26 under Finance Act 2024 and Budget 2025 amendments.
   - Comprehensive Old vs. New Regime (Sec 115BAC) comparative analyzer.
   - Capital Gains Engine factoring in the July 23, 2024 statutory cutoff (Sec 111A, 112A, immovable property, unlisted securities).
   - High-precision Marginal Relief calculation for Section 87A rebate and surcharge tiers.

2. **AI Legal Research & Legislative Knowledge Base**
   - Dual-corpus indexing for **Income-tax Act, 1961** and the upcoming **Income-tax Act, 2025**.
   - Direct section-to-clause cross-walk mapping table.
   - Verifiable statutory citations linked to CBDT circulars, notifications, and gazette announcements. Zero hallucinated legal text.

3. **Document Intelligence**
   - Form 16 (Part A & B), Form 26AS, AIS (Annual Information Statement), and Salary Slip parsers.
   - Multi-document reconciliation (Form 16 vs 26AS TDS credits vs AIS reported income).

4. **GST Intelligence & Reconciliation**
   - Deterministic invoice reconciliation between Purchase Register (Books) and GSTR-2B.
   - Automated detection of ITC discrepancies, rate mismatches, vendor filing defaults, and Rule 36(4) compliance.

5. **Tax Audit & Risk Intelligence**
   - 25+ automated compliance checks (Cash transaction limits u/s 269SS/T, 80C caps, presumptive limits u/s 44AD/ADA).
   - Severity-graded audit flags with explicit statutory sections and recommended remediation.

6. **Legislative Amendment Tracker**
   - Side-by-side visual diff of amended statutory provisions and circular impact analysis.

---

## 🏗️ Architecture

- **Backend**: Python 3.10+, FastAPI, Pydantic v2, SQLAlchemy v2, deterministic computation engines.
- **Frontend**: Next.js (App Router), TypeScript, Tailwind CSS, TanStack Query, Recharts, Lucide Icons.
- **Database**: PostgreSQL / SQLite (zero-config local quickstart), JSONB calculation breakdowns.
- **Security**: JWT authentication, PBKDF2/bcrypt hashing, multi-tenant workspace isolation.

---

## 🚀 Quick Start

### 1. Launch Backend
```bash
cd backend
python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
python -m app.db.init_db
uvicorn app.main:app --port 8000 --reload
```

### 2. Launch Frontend
```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) to view TaxOS.

---

## 📚 Documentation Directory
- [Architecture & Design](docs/ARCHITECTURE.md)
- [Database Schema & ERD](docs/DATABASE_SCHEMA.md)
- [REST API Specifications](docs/API_DOCUMENTATION.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Testing & Validation](docs/TESTING.md)
