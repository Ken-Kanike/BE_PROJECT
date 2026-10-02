"""
inference.py
============
Inference pipeline for IRCTC-Query SLM.

Features:
  - Fast autoregressive token generation with KV caching
  - Temperature, Top-P (nucleus), Top-K sampling
  - ChatML prompt formatting
  - Structured JSON tool-call and intent extraction
  - Interactive CLI testing mode

Run: python model/inference.py
"""

import os
import sys
import json
import torch
import torch.nn.functional as F
from typing import List, Dict, Any, Optional

# Local imports
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)
sys.path.append(SLM_ROOT)

from model.config import IRCTCModelConfig
from model.transformer import IRCTCQuerySLM

try:
    import sentencepiece as spm
except ImportError:
    spm = None


class IRCTCInferenceEngine:
    """End-to-end inference engine for railway query handling."""
    def __init__(
        self,
        model_path: Optional[str] = None,
        tokenizer_path: Optional[str] = None,
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
    ):
        self.device = device
        print(f"⚙️ Initializing IRCTC Inference Engine on [{self.device.upper()}]...")

        # Locate tokenizer
        if tokenizer_path is None:
            tokenizer_path = os.path.join(SLM_ROOT, "tokenizer", "tokenizer_model", "irctc_spm.model")

        if os.path.exists(tokenizer_path):
            self.sp = spm.SentencePieceProcessor()
            self.sp.load(tokenizer_path)
            self.pad_id = self.sp.pad_id() if self.sp.pad_id() != -1 else 0
            self.bos_id = self.sp.bos_id() if self.sp.bos_id() != -1 else 1
            self.eos_id = self.sp.eos_id() if self.sp.eos_id() != -1 else 2
            print(f"✅ Tokenizer loaded ({self.sp.get_piece_size():,} vocab)")
        else:
            print(f"⚠️ Tokenizer not found at: {tokenizer_path}. Using fallback mock tokenizer.")
            self.sp = None
            self.pad_id, self.bos_id, self.eos_id = 0, 1, 2

        # Locate or initialize model
        if model_path and os.path.exists(model_path):
            print(f"📦 Loading model weights from: {model_path}")
            self.model = IRCTCQuerySLM.from_pretrained(model_path, device=self.device)
        else:
            print("ℹ️ No checkpoint path provided. Initializing untrained IRCTCQuerySLM for testing.")
            cfg = IRCTCModelConfig()
            self.model = IRCTCQuerySLM(cfg).to(self.device)
            self.model.eval()

        param_info = self.model.count_parameters()
        print(f"🧠 Model ready: {param_info['unique_params']:,} unique parameters")

    def encode(self, text: str) -> List[int]:
        if self.sp is not None:
            return self.sp.encode_as_ids(text)
        return [ord(c) % 32000 for c in text]

    def decode(self, token_ids: List[int]) -> str:
        if self.sp is not None:
            return self.sp.decode(token_ids)
        return "".join([chr(tid % 128) for tid in token_ids if tid > 3])

    @torch.inference_mode()
    def generate(
        self,
        prompt: str,
        max_new_tokens: int = 128,
        temperature: float = 0.7,
        top_p: float = 0.9,
        top_k: int = 40,
        stop_tokens: Optional[List[str]] = None,
    ) -> str:
        """Autoregressive generation with KV caching."""
        tokens = [self.bos_id] + self.encode(prompt)
        input_ids = torch.tensor([tokens], dtype=torch.long, device=self.device)

        generated_tokens = []
        kv_caches = None

        # Prefill prompt
        output = self.model(input_ids, kv_caches=None, start_pos=0)
        logits = output["logits"][:, -1, :]
        kv_caches = output["kv_caches"]

        # Decode step-by-step
        curr_pos = input_ids.shape[1]
        for _ in range(max_new_tokens):
            if temperature > 0.0:
                logits = logits / temperature

                # Top-K filtering
                if top_k > 0:
                    v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                    logits[logits < v[:, [-1]]] = -float("Inf")

                # Top-P (nucleus) filtering
                if 0.0 < top_p < 1.0:
                    sorted_logits, sorted_indices = torch.sort(logits, descending=True)
                    cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
                    sorted_indices_to_remove = cumulative_probs > top_p
                    sorted_indices_to_remove[..., 1:] = sorted_indices_to_remove[..., :-1].clone()
                    sorted_indices_to_remove[..., 0] = 0
                    indices_to_remove = sorted_indices_to_remove.scatter(1, sorted_indices, sorted_indices_to_remove)
                    logits[indices_to_remove] = -float("Inf")

                probs = F.softmax(logits, dim=-1)
                next_token = torch.multinomial(probs, num_samples=1)
            else:
                next_token = torch.argmax(logits, dim=-1, keepdim=True)

            token_id = next_token.item()
            if token_id in (self.eos_id, self.pad_id):
                break

            generated_tokens.append(token_id)

            # Step forward single token with KV cache
            next_input = torch.tensor([[token_id]], dtype=torch.long, device=self.device)
            out = self.model(next_input, kv_caches=kv_caches, start_pos=curr_pos)
            logits = out["logits"][:, -1, :]
            kv_caches = out["kv_caches"]
            curr_pos += 1

            # Check stop words
            decoded_so_far = self.decode(generated_tokens)
            if stop_tokens and any(stop in decoded_so_far for stop in stop_tokens):
                break

        return self.decode(generated_tokens)

    def chat(self, user_query: str, system_prompt: str = "You are IRCTC Query Assistant.") -> Dict[str, Any]:
        """Formats query in ChatML format and parses the response."""
        prompt = f"<|system|>{system_prompt}<|user|>{user_query}<|assistant|>"
        raw_output = self.generate(
            prompt,
            max_new_tokens=150,
            temperature=0.4,
            stop_tokens=["<|user|>", "<|endoftext|>"],
        )
        return self.parse_response(raw_output)

    def parse_response(self, text: str) -> Dict[str, Any]:
        """Parses tool call JSON if present, otherwise returns conversational text."""
        result = {
            "type": "message",
            "content": text.strip(),
            "tool_call": None,
        }

        # Check for tool call tags
        if "<|tool_call|>" in text:
            parts = text.split("<|tool_call|>")
            result["content"] = parts[0].strip()
            json_str = parts[1].split("<|")[0].strip()
            try:
                result["tool_call"] = json.loads(json_str)
                result["type"] = "tool_call"
            except Exception:
                result["tool_call"] = {"raw": json_str}

        return result


def main():
    print("=" * 60)
    print("🚂 IRCTC-Query SLM — Interactive Inference CLI")
    print("=" * 60)

    engine = IRCTCInferenceEngine()
    print("\n💡 Type a railway query (or 'exit' to quit):")
    print("   Examples:")
    print("     - Search trains from Mumbai to Delhi on 15 Oct")
    print("     - 12951 की लाइव रनिंग स्थिति क्या है?")
    print("     - PNR 4521896325 चा स्टेटस सांगा\n")

    while True:
        try:
            query = input("🧑 User: ").strip()
            if not query or query.lower() in ("exit", "quit"):
                break
            res = engine.chat(query)
            print(f"🤖 AI [{res['type']}]: {res['content']}")
            if res["tool_call"]:
                print(f"🔧 Tool Call: {json.dumps(res['tool_call'], indent=2)}")
            print("-" * 50)
        except (KeyboardInterrupt, EOFError):
            break

    print("\nExiting IRCTC SLM CLI.")


if __name__ == "__main__":
    main()
