from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.schemas.digital_twin import (
    DigitalTwinResponse,
    TwinTimelineEvent,
    TwinDependencyNode,
    RecalculationTriggerRequest,
    RecalculationImpactResponse
)
from app.services.digital_twin.engine import (
    get_digital_twin,
    recalculate_digital_twin_node
)

router = APIRouter()

@router.get("/{taxpayer_id}", response_model=DigitalTwinResponse)
def get_taxpayer_digital_twin(taxpayer_id: str):
    """Retrieve full Adaptive Tax Digital Twin state, profile, summary, dependency graph, and risks."""
    return get_digital_twin(taxpayer_id)

@router.get("/{taxpayer_id}/timeline", response_model=List[TwinTimelineEvent])
def get_twin_timeline(taxpayer_id: str):
    """Retrieve chronological financial and tax events modifying the digital twin."""
    twin = get_digital_twin(taxpayer_id)
    return twin.timeline

@router.get("/{taxpayer_id}/dependencies", response_model=Dict[str, Any])
def get_twin_dependencies(taxpayer_id: str):
    """Retrieve nodes and directed edges of the legal-financial dependency graph."""
    twin = get_digital_twin(taxpayer_id)
    return {
        "nodes": [n.dict() for n in twin.nodes],
        "edges": [e.dict() for e in twin.edges],
        "total_nodes": len(twin.nodes),
        "total_edges": len(twin.edges)
    }

@router.post("/recalculate", response_model=RecalculationImpactResponse)
def recalculate_node(req: RecalculationTriggerRequest):
    """Trigger reactive recalculation across downstream dependent nodes for a modified transaction/metric."""
    return recalculate_digital_twin_node(req.modified_node_id, req.new_value)
