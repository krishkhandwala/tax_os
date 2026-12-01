"""
TaxOS Kaggle Cloud GPU Training Manager
Automates pushing training notebooks to Kaggle GPU kernels, monitoring execution,
and downloading trained LoRA adapters using Kaggle Access Tokens.
"""

import json
import os
import urllib.request
from typing import Dict, Any, Optional, List

KAGGLE_TOKEN = os.environ.get("KAGGLE_API_TOKEN", "KGAT_f1ae049ec5c5cc07874326ff0d2a0924")
KAGGLE_USER = os.environ.get("KAGGLE_USERNAME", "krishkhandwala")
KERNEL_SLUG = "taxos-qwen2-5-1-5b-training"


def get_headers() -> Dict[str, str]:
    return {
        "Authorization": f"Bearer {KAGGLE_TOKEN}",
        "Content-Type": "application/json"
    }


def push_notebook_to_kaggle(notebook_path: str = "backend/training/train_taxos_qwen.ipynb") -> Dict[str, Any]:
    """Pushes local Jupyter notebook directly to Kaggle GPU cloud kernel."""
    if not os.path.exists(notebook_path):
        raise FileNotFoundError(f"Notebook file not found: {notebook_path}")

    with open(notebook_path, "r", encoding="utf-8") as f:
        nb_content = f.read()

    payload = {
        "slug": f"{KAGGLE_USER}/{KERNEL_SLUG}",
        "newTitle": "TaxOS Qwen2.5-1.5B Training",
        "text": nb_content,
        "language": "python",
        "kernelType": "notebook",
        "isPrivate": True,
        "enableGpu": True,
        "enableInternet": True
    }

    req = urllib.request.Request(
        "https://www.kaggle.com/api/v1/kernels/push",
        data=json.dumps(payload).encode("utf-8"),
        headers=get_headers()
    )

    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def list_kaggle_kernels() -> List[Dict[str, Any]]:
    url = f"https://www.kaggle.com/api/v1/kernels/list?user={KAGGLE_USER}"
    req = urllib.request.Request(url, headers=get_headers())
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


if __name__ == "__main__":
    res = push_notebook_to_kaggle()
    print("Kaggle Kernel Push Status:", res)
