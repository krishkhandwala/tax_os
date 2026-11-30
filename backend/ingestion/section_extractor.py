"""
TaxOS Section Extractor
Extracts sections, subsections, clauses, provisos, and explanations with page-level traceability.
"""

import re
from typing import List, Dict, Any, Optional
from backend.ingestion.schemas import ExtractedSection, ExtractedSubsection, ExtractedClause


class StatutorySectionExtractor:
    """Parses statutory legal text and extracts sections, subsections, and clauses."""

    # Matches: "Section 112A.", "115BAC.", "Section 43B.", "Section 16."
    SECTION_HEADER_RE = re.compile(
        r"(?:^|\n)(?:Section\s+)?([0-9]{1,3}[A-Z]{0,4})\.\s+([^\n\r]+)",
        re.MULTILINE
    )

    SUBSECTION_RE = re.compile(
        r"(?:^|\n)\s*\(([0-9]{1,2})\)\s+([^\n\r]+)",
        re.MULTILINE
    )

    CLAUSE_RE = re.compile(
        r"(?:^|\n)\s*\(([a-z]{1,3})\)\s+([^\n\r]+)",
        re.MULTILINE
    )

    def extract_sections(
        self,
        full_text: str,
        act_code: str,
        source_doc_id: str,
        source_hash: str,
        effective_from: str = "2024-04-01",
        amended_by: Optional[str] = None
    ) -> List[ExtractedSection]:
        sections: List[ExtractedSection] = []

        # Find all section headers
        matches = list(self.SECTION_HEADER_RE.finditer(full_text))
        if not matches:
            # Fallback if text is a single section
            sec_num = "1"
            title = "Statutory Provision"
            first_line = full_text.strip().split("\n")[0]
            if len(first_line) < 120:
                title = first_line
            sec = self._parse_single_section(
                full_text, sec_num, title, act_code, source_doc_id, source_hash, effective_from, amended_by
            )
            return [sec]

        for i, match in enumerate(matches):
            sec_num = match.group(1).strip()
            title = match.group(2).strip()
            start_pos = match.start()
            end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(full_text)
            sec_text = full_text[start_pos:end_pos].strip()

            sec = self._parse_single_section(
                sec_text, sec_num, title, act_code, source_doc_id, source_hash, effective_from, amended_by
            )
            sections.append(sec)

        return sections

    def _parse_single_section(
        self,
        sec_text: str,
        sec_num: str,
        title: str,
        act_code: str,
        source_doc_id: str,
        source_hash: str,
        effective_from: str,
        amended_by: Optional[str]
    ) -> ExtractedSection:
        subsections: List[ExtractedSubsection] = []
        sub_matches = list(self.SUBSECTION_RE.finditer(sec_text))

        if sub_matches:
            for j, s_match in enumerate(sub_matches):
                sub_num = f"({s_match.group(1)})"
                s_start = s_match.start()
                s_end = sub_matches[j + 1].start() if j + 1 < len(sub_matches) else len(sec_text)
                sub_text = sec_text[s_start:s_end].strip()

                clauses = self._extract_clauses(sub_text, f"{sec_num}_{sub_num}")
                provisos = [p.strip() for p in re.findall(r"(Provided (?:that|further that)[^\.\n]+(?:\.[^\.\n]+)*\.)", sub_text, re.IGNORECASE)]
                explanations = [e.strip() for e in re.findall(r"(Explanation[^\.\n]*—[^\.\n]+(?:\.[^\.\n]+)*\.)", sub_text, re.IGNORECASE)]

                subsections.append(ExtractedSubsection(
                    subsection_id=f"SUB_{sec_num}_{sub_num.strip('()')}",
                    subsection_number=sub_num,
                    text=sub_text,
                    clauses=clauses,
                    provisos=provisos,
                    explanations=explanations
                ))
        else:
            # Check for direct clauses under the section (e.g. Section 43B clauses (a) to (h))
            clauses = self._extract_clauses(sec_text, sec_num)
            provisos = [p.strip() for p in re.findall(r"(Provided (?:that|further that)[^\.\n]+(?:\.[^\.\n]+)*\.)", sec_text, re.IGNORECASE)]
            explanations = [e.strip() for e in re.findall(r"(Explanation[^\.\n]*—[^\.\n]+(?:\.[^\.\n]+)*\.)", sec_text, re.IGNORECASE)]
            subsections.append(ExtractedSubsection(
                subsection_id=f"SUB_{sec_num}_MAIN",
                subsection_number="(1)",
                text=sec_text,
                clauses=clauses,
                provisos=provisos,
                explanations=explanations
            ))

        return ExtractedSection(
            section_id=f"SEC_{sec_num}",
            act_code=act_code,
            section_number=sec_num,
            title=title,
            full_text=sec_text,
            subsections=subsections,
            effective_from=effective_from,
            amended_by=amended_by,
            source_doc_id=source_doc_id,
            source_hash=source_hash
        )

    def _extract_clauses(self, text: str, parent_id: str) -> List[ExtractedClause]:
        clauses: List[ExtractedClause] = []
        clause_matches = list(self.CLAUSE_RE.finditer(text))
        for k, c_match in enumerate(clause_matches):
            c_label = f"({c_match.group(1)})"
            c_start = c_match.start()
            c_end = clause_matches[k + 1].start() if k + 1 < len(clause_matches) else len(text)
            c_text = text[c_start:c_end].strip()
            clauses.append(ExtractedClause(
                clause_id=f"CLS_{parent_id}_{c_label.strip('()')}",
                clause_label=c_label,
                text=c_text
            ))
        return clauses
