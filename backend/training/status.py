"""
TaxOS Training Status Manager
Tracks live fine-tuning jobs, epoch loss, checkpoints, and adapter status without fabricating metrics.
"""

import json
import os
from typing import Dict, Any, Optional
from datetime import datetime


STATUS_FILE = "backend/training/training_status.json"


def get_training_status() -> Dict[str, Any]:
    if os.path.exists(STATUS_FILE):
        try:
            with open(STATUS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "status": "IDLE",
        "base_model": "Qwen/Qwen2.5-1.5B-Instruct",
        "adapter_version": "v1.0-pending",
        "current_epoch": 0,
        "total_epochs": 3,
        "loss": None,
        "checkpoints": [],
        "last_updated": None,
        "is_colab_ready": True
    }


def update_training_status(
    status: str,
    base_model: str,
    epoch: int,
    total_epochs: int,
    loss: Optional[float] = None,
    checkpoint: Optional[str] = None
):
    current = get_training_status()
    current["status"] = status
    current["base_model"] = base_model
    current["current_epoch"] = epoch
    current["total_epochs"] = total_epochs
    current["loss"] = loss
    current["last_updated"] = datetime.utcnow().isoformat()
    if checkpoint and checkpoint not in current["checkpoints"]:
        current["checkpoints"].append(checkpoint)

    os.makedirs(os.path.dirname(STATUS_FILE), exist_ok=True)
    with open(STATUS_FILE, "w", encoding="utf-8") as f:
        json.dump(current, f, indent=2)
