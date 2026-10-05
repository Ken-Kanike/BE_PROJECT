"""
config.py
=========
Model configuration and hyperparameters for IRCTC-Query SLM (~66.7M parameters).
Fully compatible with HuggingFace PretrainedConfig.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class IRCTCModelConfig:
    """Hyperparameters for IRCTC-Query Small Language Model."""
    vocab_size: int = 32000
    d_model: int = 512
    n_layers: int = 12
    n_heads: int = 8
    d_head: int = 64              # d_model // n_heads = 512 // 8 = 64
    d_ff: int = 2048              # 4 * d_model
    max_seq_len: int = 1024       # Context window
    rope_theta: float = 10000.0   # RoPE base frequency
    norm_eps: float = 1e-5        # RMSNorm epsilon
    dropout: float = 0.0          # Dropout rate (0.0 for pretraining)
    tie_word_embeddings: bool = True  # Weight tying between embedding and lm_head
    initializer_range: float = 0.02
    pad_token_id: int = 0
    bos_token_id: int = 1
    eos_token_id: int = 2

    # Inference generation defaults
    max_new_tokens: int = 256
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 40

    def to_dict(self):
        return {k: getattr(self, k) for k in self.__dataclass_fields__}

    @classmethod
    def from_dict(cls, data: dict):
        valid_keys = cls.__dataclass_fields__.keys()
        filtered = {k: v for k, v in data.items() if k in valid_keys}
        return cls(**filtered)
