"""
transformer.py
==============
Full IRCTC-Query Small Language Model (~66.7M Parameters).

Features:
  - 12 Transformer Blocks with Pre-RMSNorm
  - Rotary Position Embeddings (RoPE)
  - SwiGLU non-linearities
  - Tied Token Embedding & Output LM Head weights
  - HuggingFace-compatible checkpoint saving and loading
"""

import os
import json
import torch
import torch.nn as nn
from typing import Optional, Tuple, Union, Dict, Any
from .config import IRCTCModelConfig
from .attention import RMSNorm, SwiGLU, CausalSelfAttention, precompute_rope_freqs_cis


class TransformerBlock(nn.Module):
    """Single Transformer Block with Pre-RMSNorm and Residual Connections."""
    def __init__(self, config: IRCTCModelConfig):
        super().__init__()
        self.attn_norm = RMSNorm(config.d_model, eps=config.norm_eps)
        self.attn = CausalSelfAttention(config)
        self.ffn_norm = RMSNorm(config.d_model, eps=config.norm_eps)
        self.ffn = SwiGLU(config.d_model, config.d_ff)

    def forward(
        self,
        x: torch.Tensor,
        freqs_cis: torch.Tensor,
        mask: Optional[torch.Tensor] = None,
        kv_cache: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
    ) -> Tuple[torch.Tensor, Optional[Tuple[torch.Tensor, torch.Tensor]]]:
        # Pre-norm Self-Attention + Residual
        norm_x = self.attn_norm(x)
        attn_out, new_kv_cache = self.attn(norm_x, freqs_cis=freqs_cis, mask=mask, kv_cache=kv_cache)
        x = x + attn_out

        # Pre-norm FFN + Residual
        norm_x = self.ffn_norm(x)
        x = x + self.ffn(norm_x)

        return x, new_kv_cache


class IRCTCQuerySLM(nn.Module):
    """
    Decoder-only Multilingual Railway Small Language Model.
    Architecture: ~66.7M parameters, 12 layers, 512 hidden dimension.
    """
    def __init__(self, config: IRCTCModelConfig):
        super().__init__()
        self.config = config

        # Token Embedding
        self.tok_embeddings = nn.Embedding(config.vocab_size, config.d_model)

        # Transformer Layers
        self.layers = nn.ModuleList([TransformerBlock(config) for _ in range(config.n_layers)])

        # Final RMSNorm
        self.norm = RMSNorm(config.d_model, eps=config.norm_eps)

        # Output LM Head (Weight-tied with embedding)
        self.lm_head = nn.Linear(config.d_model, config.vocab_size, bias=False)
        if config.tie_word_embeddings:
            self.lm_head.weight = self.tok_embeddings.weight

        # Precompute RoPE freqs
        freqs_cis = precompute_rope_freqs_cis(
            dim=config.d_head,
            max_seq_len=config.max_seq_len,
            theta=config.rope_theta,
        )
        self.register_buffer("freqs_cis", freqs_cis, persistent=False)

        # Initialize weights
        self.apply(self._init_weights)

    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            torch.nn.init.normal_(module.weight, mean=0.0, std=self.config.initializer_range)
            if module.bias is not None:
                torch.nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            torch.nn.init.normal_(module.weight, mean=0.0, std=self.config.initializer_range)

    def count_parameters(self) -> Dict[str, int]:
        """Calculates total and trainable parameter counts."""
        total = sum(p.numel() for p in self.parameters())
        trainable = sum(p.numel() for p in self.parameters() if p.requires_grad)
        # Note: If weights are tied, count once
        tied_saving = self.tok_embeddings.weight.numel() if self.config.tie_word_embeddings else 0
        return {
            "total_params": total,
            "trainable_params": trainable,
            "unique_params": total - tied_saving,
        }

    def forward(
        self,
        input_ids: torch.Tensor,
        labels: Optional[torch.Tensor] = None,
        kv_caches: Optional[list] = None,
        start_pos: int = 0,
    ) -> Dict[str, Any]:
        """
        Forward pass.
        Args:
            input_ids: (batch_size, seq_len)
            labels: (batch_size, seq_len) optional for cross-entropy loss
            kv_caches: list of cached (k, v) tuples per layer for generation
            start_pos: position offset for RoPE during autoregressive decoding
        """
        batch_size, seq_len = input_ids.shape
        device = input_ids.device

        # Token embeddings
        h = self.tok_embeddings(input_ids)

        # Slice RoPE frequencies for current position range
        freqs_cis = self.freqs_cis[start_pos : start_pos + seq_len].to(device)

        # Forward through transformer blocks
        new_kv_caches = []
        for i, layer in enumerate(self.layers):
            cache_i = kv_caches[i] if kv_caches is not None else None
            h, new_cache = layer(h, freqs_cis=freqs_cis, kv_cache=cache_i)
            new_kv_caches.append(new_cache)

        # Final normalization
        h = self.norm(h)

        # Logits projection
        logits = self.lm_head(h)  # (batch_size, seq_len, vocab_size)

        loss = None
        if labels is not None:
            # Shift so that tokens < n predict n
            shift_logits = logits[..., :-1, :].contiguous()
            shift_labels = labels[..., 1:].contiguous()
            loss_fn = nn.CrossEntropyLoss(ignore_index=-100)
            loss = loss_fn(shift_logits.view(-1, self.config.vocab_size), shift_labels.view(-1))

        return {
            "logits": logits,
            "loss": loss,
            "kv_caches": new_kv_caches,
        }

    def save_pretrained(self, save_directory: str):
        """Saves model weights and configuration to disk."""
        os.makedirs(save_directory, exist_ok=True)
        # Save config
        config_path = os.path.join(save_directory, "config.json")
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(self.config.to_dict(), f, indent=2)

        # Save weights
        weights_path = os.path.join(save_directory, "pytorch_model.bin")
        torch.save(self.state_dict(), weights_path)
        print(f"💾 Model saved to: {save_directory}")

    @classmethod
    def from_pretrained(cls, load_directory: str, device: str = "cpu"):
        """Loads model weights and configuration from disk."""
        config_path = os.path.join(load_directory, "config.json")
        with open(config_path, "r", encoding="utf-8") as f:
            config_dict = json.load(f)
        config = IRCTCModelConfig.from_dict(config_dict)

        model = cls(config)
        weights_path = os.path.join(load_directory, "pytorch_model.bin")
        if not os.path.exists(weights_path):
            # check for safetensors if available
            st_path = os.path.join(load_directory, "model.safetensors")
            if os.path.exists(st_path):
                from safetensors.torch import load_file
                state_dict = load_file(st_path)
            else:
                raise FileNotFoundError(f"No model weights found in {load_directory}")
        else:
            state_dict = torch.load(weights_path, map_location=device)

        model.load_state_dict(state_dict)
        model.to(device)
        model.eval()
        return model
