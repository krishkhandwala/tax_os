"""
TaxOS Model Training Configuration
Configurable settings for Qwen2.5-1.5B-Instruct LoRA/QLoRA fine-tuning.
"""

from typing import List
from pydantic import BaseModel, Field


class FineTuningConfig(BaseModel):
    base_model_name: str = Field(default="Qwen/Qwen2.5-1.5B-Instruct", description="Hugging Face foundation model ID")
    output_dir: str = Field(default="backend/models/taxos_qwen_adapter", description="Path to save trained LoRA adapters")
    train_dataset_path: str = Field(default="backend/dataset/train.jsonl")
    val_dataset_path: str = Field(default="backend/dataset/val.jsonl")
    
    # LoRA Hyperparameters
    lora_r: int = Field(default=16, description="LoRA rank dimension")
    lora_alpha: int = Field(default=32, description="LoRA scaling factor")
    lora_dropout: float = Field(default=0.05, description="LoRA dropout rate")
    target_modules: List[str] = Field(
        default=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        description="Attention and MLP projection layers to adapt"
    )
    
    # Training Parameters
    learning_rate: float = Field(default=2e-4)
    num_train_epochs: int = Field(default=3)
    per_device_train_batch_size: int = Field(default=2)
    gradient_accumulation_steps: int = Field(default=4)
    max_seq_length: int = Field(default=1024)
    warmup_ratio: float = Field(default=0.05)
    weight_decay: float = Field(default=0.01)
    fp16: bool = Field(default=False)
    bf16: bool = Field(default=False)
    use_qlora_4bit: bool = Field(default=False, description="Set True for cloud GPU (Colab T4)")
