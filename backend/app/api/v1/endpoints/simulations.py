from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.schemas.simulation import (
    SimulationCreateRequest,
    SimulationResultResponse
)
from app.services.simulation.engine import (
    run_counterfactual_simulation,
    list_simulations,
    SAVED_SIMULATIONS
)

router = APIRouter()

@router.post("", response_model=SimulationResultResponse)
def create_simulation(req: SimulationCreateRequest):
    """Run a deterministic counterfactual tax simulation comparing baseline vs alternative financial decisions."""
    return run_counterfactual_simulation(req)

@router.get("", response_model=List[Dict[str, Any]])
def get_all_simulations():
    """List historical what-if tax decision simulations."""
    return list_simulations()

@router.get("/{sim_id}", response_model=Dict[str, Any])
def get_simulation_by_id(sim_id: str):
    """Retrieve detailed simulation comparison breakdown."""
    sims = list_simulations()
    for s in sims:
        if s.get("id") == sim_id:
            return s
    raise HTTPException(status_code=404, detail="Simulation not found")
