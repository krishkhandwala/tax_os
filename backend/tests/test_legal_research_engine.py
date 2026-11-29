import pytest
from app.schemas.legal import ResearchQueryRequest
from app.services.legal.search import answer_research_query, find_provisions, get_section_mapping

def test_find_provisions_direct_section():
    results = find_provisions(section_number="112A")
    assert len(results) > 0
    assert results[0]["section_number"] == "112A"
    assert "12.5" in results[0]["summary"]

def test_section_mapping_1961_to_2025():
    mapping = get_section_mapping("115BAC")
    assert mapping is not None
    assert mapping["new_act_code"] == "ITA_2025"
    assert mapping["legacy_section"] == "115BAC"

def test_research_query_capital_gains():
    req = ResearchQueryRequest(query="What is the LTCG tax rate on listed equity shares after Budget 2024?")
    res = answer_research_query(req)
    assert res.is_authoritative is True
    assert "12.5%" in res.direct_answer
    assert "1,25,000" in res.direct_answer
    assert len(res.citations) > 0
    assert any("112A" in c.section for c in res.citations)

def test_research_query_new_regime_standard_deduction():
    req = ResearchQueryRequest(query="What is the standard deduction and 87A rebate under new regime?")
    res = answer_research_query(req)
    assert "75,000" in res.direct_answer or "75,000" in res.statutory_analysis
    assert "7,00,000" in res.direct_answer
