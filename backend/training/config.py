"""
TaxOS Model Training Configuration (v2 — DoRA / QLoRA Graph-SelfRAG)
Configurable settings for Qwen2.5-1.5B-Instruct (CPU-friendly) or Qwen2.5-3B-Instruct (GPU)
fine-tuning on the Graph-Aware Self-RAG Indian Statutory Dataset.
"""

from typing import List
from pydantic import BaseModel, Field


class FineTuningConfig(BaseModel):
    base_model_name: str = Field(
        default="Qwen/Qwen2.5-1.5B-Instruct",
        description="Hugging Face foundation model ID (Qwen/Qwen2.5-1.5B-Instruct or Qwen/Qwen2.5-3B-Instruct)"
    )
    output_dir: str = Field(
        default="backend/models/taxos_qwen_adapter",
        description="Directory storing trained PEFT LoRA/DoRA adapters"
    )
    train_dataset_path: str = Field(default="backend/dataset/train.jsonl")
    val_dataset_path: str = Field(default="backend/dataset/val.jsonl")
    test_dataset_path: str = Field(default="backend/dataset/test.jsonl")

    # Upgraded PEFT Hyperparameters (DoRA + Higher Rank)
    lora_r: int = Field(default=32, description="LoRA/DoRA rank dimension")
    lora_alpha: int = Field(default=64, description="LoRA scaling factor")
    lora_dropout: float = Field(default=0.05, description="Adapter dropout rate")
    use_dora: bool = Field(default=True, description="Weight-Decomposed Low-Rank Adaptation (DoRA, ICML 2024)")
    target_modules: List[str] = Field(
        default=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        description="All attention and MLP linear projections"
    )

    # SFT Training Hyperparameters
    learning_rate: float = Field(default=2e-4)
    num_train_epochs: int = Field(default=5)
    per_device_train_batch_size: int = Field(default=2)
    gradient_accumulation_steps: int = Field(default=4)
    max_seq_length: int = Field(default=1024)
    warmup_ratio: float = Field(default=0.08)
    weight_decay: float = Field(default=0.01)
    lr_scheduler_type: str = Field(default="cosine")
    fp16: bool = Field(default=True)
    bf16: bool = Field(default=False)
    use_qlora_4bit: bool = Field(default=False, description="Optional 4-bit NF4 for 3B+ models on T4")
