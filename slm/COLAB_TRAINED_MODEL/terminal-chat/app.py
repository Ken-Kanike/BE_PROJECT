"""
🚆 IRCTC SLM FastAPI Server with Real-Time Pipeline Streaming
============================================================
Exposes SSE endpoint '/api/chat' that streams each state in real-time:
  Step 1: SLM Neural Inference (NLU)
  Step 2: Tool Call Parsing
  Step 3: Railway API Tool Execution
  Step 4: Natural Language (NLP) Conversational Synthesis
"""

import os
import sys
import io
import json
import time
import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

# Windows console encoding fix
if sys.platform == "win32":
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "buffer"):
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

from railway_engine import execute_tool, synthesize_nlp_response

# Shared model handles
MODEL = None
TOKENIZER = None
DEVICE = "cpu"
PROMPT_TEMPLATE = "<|user|>\n{q}\n<|assistant|>\n"
PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(PACKAGE_DIR, "static")


def locate_base_model():
    """Locates local base model directory or returns HuggingFace model ID."""
    this_dir = PACKAGE_DIR
    parent_dir = os.path.dirname(this_dir)
    grandparent_dir = os.path.dirname(parent_dir)

    candidates = [
        os.path.join(parent_dir, "TinyLlama-1.1B-Chat-v1.0"),
        os.path.join(this_dir, "TinyLlama-1.1B-Chat-v1.0"),
        os.path.join(grandparent_dir, "TinyLlama-1.1B-Chat-v1.0"),
        os.path.join(parent_dir, "base_model"),
        os.path.join(this_dir, "base_model"),
    ]
    for cand in candidates:
        if os.path.isdir(cand) and os.path.exists(os.path.join(cand, "model.safetensors")):
            cfg_file = os.path.join(cand, "config.json")
            if not os.path.exists(cfg_file):
                try:
                    from transformers import AutoConfig
                    AutoConfig.from_pretrained("TinyLlama/TinyLlama-1.1B-Chat-v1.0").save_pretrained(cand)
                except Exception:
                    pass
            return os.path.abspath(cand)
    return "TinyLlama/TinyLlama-1.1B-Chat-v1.0"


def locate_lora_model():
    """Locates the fine-tuned LoRA adapter folder."""
    this_dir = PACKAGE_DIR
    parent_dir = os.path.dirname(this_dir)
    grandparent_dir = os.path.dirname(parent_dir)

    candidates = [
        os.path.join(parent_dir, "irctc_slm_lora_package", "lora_model"),
        os.path.join(this_dir, "lora_model"),
        os.path.join(parent_dir, "lora_model"),
        os.path.join(grandparent_dir, "COLAB_TRAINED_MODEL", "irctc_slm_lora_package", "lora_model"),
    ]
    for cand in candidates:
        if os.path.isdir(cand) and os.path.exists(os.path.join(cand, "adapter_config.json")):
            return os.path.abspath(cand)
    raise FileNotFoundError(f"Could not find 'lora_model' folder with adapter_config.json in candidates: {candidates}")


def init_slm():
    """Loads base model + LoRA adapter into memory."""
    global MODEL, TOKENIZER, DEVICE

    lora_dir = locate_lora_model()
    base_model_path = locate_base_model()
    print(f"\n📂 Loading LoRA Adapter from: {lora_dir}")
    print(f"🤖 Base Model: {base_model_path}")

    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"⚙️  Inference Device: {DEVICE.upper()}")

    print("⏳ Loading tokenizer...")
    tok = AutoTokenizer.from_pretrained(lora_dir)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "left"

    print("⏳ Loading base weights...")
    if DEVICE == "cuda":
        base_model = AutoModelForCausalLM.from_pretrained(
            base_model_path,
            device_map="auto",
            dtype=torch.float16,
        )
    else:
        try:
            torch.set_num_threads(min(8, os.cpu_count() or 4))
        except Exception:
            pass
        base_model = AutoModelForCausalLM.from_pretrained(
            base_model_path,
            dtype=torch.float32,
            low_cpu_mem_usage=True,
        )

    print("⏳ Attaching LoRA adapter...")
    model = PeftModel.from_pretrained(base_model, lora_dir)
    model.eval()
    print("✅ Model loaded and warm in memory!\n")

    MODEL = model
    TOKENIZER = tok


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load the model once
    init_slm()
    yield
    # Shutdown
    print("Shutting down IRCTC SLM Server...")


app = FastAPI(title="IRCTC SLM Server", lifespan=lifespan)

# Mount static folder
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class QueryRequest(BaseModel):
    query: str


def extract_tool_call(output_text: str):
    """Extracts first JSON tool call dictionary."""
    idx = output_text.find("{")
    if idx < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(output_text[idx:])
        if isinstance(obj, dict) and ("tool" in obj or "arguments" in obj):
            return obj
    except json.JSONDecodeError:
        pass
    return None


async def run_pipeline_stream(user_query: str) -> AsyncGenerator[str, None]:
    """Streams each state of the agent in real time over SSE."""
    t_start = time.time()

    # Step 1: Initiating SLM Neural Inference
    yield f"data: {json.dumps({'type': 'step', 'step': 1, 'name': 'SLM Neural Inference', 'detail': 'Running TinyLlama-1.1B + LoRA forward pass...', 'status': 'running'})}\n\n"
    await asyncio.sleep(0.05)

    # Perform inference in thread pool to prevent blocking event loop
    loop = asyncio.get_event_loop()
    
    def generate_fn():
        prompt = PROMPT_TEMPLATE.format(q=user_query)
        inputs = TOKENIZER(prompt, return_tensors="pt", truncation=True, max_length=512)
        inputs = {k: v.to(MODEL.device) for k, v in inputs.items() if k in ("input_ids", "attention_mask")}
        with torch.no_grad():
            out = MODEL.generate(
                **inputs,
                max_new_tokens=80,
                do_sample=False,
                pad_token_id=TOKENIZER.pad_token_id,
                eos_token_id=TOKENIZER.eos_token_id,
            )
        gen_tokens = out[0][inputs["input_ids"].shape[1] :]
        return TOKENIZER.decode(gen_tokens, skip_special_tokens=True).strip()

    t_inf_start = time.time()
    raw_output = await loop.run_in_executor(None, generate_fn)
    inf_latency_ms = round((time.time() - t_inf_start) * 1000, 1)

    # Step 1 Complete
    yield f"data: {json.dumps({'type': 'step', 'step': 1, 'name': 'SLM Neural Inference', 'detail': f'Forward pass complete ({inf_latency_ms} ms)', 'status': 'done', 'latency_ms': inf_latency_ms})}\n\n"
    await asyncio.sleep(0.05)

    # Step 2: Parse Tool Call
    yield f"data: {json.dumps({'type': 'step', 'step': 2, 'name': 'Tool Call Parsing', 'detail': 'Parsing and validating JSON tool call...', 'status': 'running'})}\n\n"
    await asyncio.sleep(0.05)

    tool_call = extract_tool_call(raw_output)
    tool_name = tool_call.get("tool") if tool_call else None
    tool_args = tool_call.get("arguments", {}) if tool_call else {}
    tool_label = tool_name if tool_name else "Direct Response"

    yield f"data: {json.dumps({'type': 'step', 'step': 2, 'name': 'Tool Call Parsing', 'detail': f'Detected tool: {tool_label}', 'status': 'done', 'raw_output': raw_output, 'tool_call': tool_call})}\n\n"
    await asyncio.sleep(0.05)

    # Step 3: Tool Execution (Railway Engine)
    target_engine = tool_name if tool_name else "general knowledge base"
    yield f"data: {json.dumps({'type': 'step', 'step': 3, 'name': 'Railway Tool Execution', 'detail': f'Invoking {target_engine}...', 'status': 'running'})}\n\n"
    await asyncio.sleep(0.08)

    if tool_name:
        tool_result = execute_tool(tool_name, tool_args)
    else:
        tool_result = {"status": "direct_conversational", "message": "No external tool required"}

    yield f"data: {json.dumps({'type': 'step', 'step': 3, 'name': 'Railway Tool Execution', 'detail': 'Railway data fetched successfully', 'status': 'done', 'tool_result': tool_result})}\n\n"
    await asyncio.sleep(0.05)

    # Step 4: NLP Conversational Synthesis
    yield f"data: {json.dumps({'type': 'step', 'step': 4, 'name': 'Natural Language Synthesis', 'detail': 'Generating conversational response...', 'status': 'running'})}\n\n"
    await asyncio.sleep(0.05)

    nlp_reply = synthesize_nlp_response(user_query, tool_name, tool_args, tool_result, raw_output)
    total_time_ms = round((time.time() - t_start) * 1000, 1)

    yield f"data: {json.dumps({'type': 'step', 'step': 4, 'name': 'Natural Language Synthesis', 'detail': 'Conversational response synthesized', 'status': 'done'})}\n\n"
    await asyncio.sleep(0.05)

    # Final Payload
    payload = {
        "type": "final",
        "query": user_query,
        "nlp_response": nlp_reply,
        "tool_call": tool_call,
        "tool_result": tool_result,
        "raw_slm_output": raw_output,
        "telemetry": {
            "inference_ms": inf_latency_ms,
            "total_ms": total_time_ms,
            "device": DEVICE.upper(),
            "tool_detected": tool_name or "None",
        }
    }
    yield f"data: {json.dumps(payload)}\n\n"


@app.post("/api/chat")
async def chat_endpoint(req: QueryRequest):
    return StreamingResponse(
        run_pipeline_stream(req.query),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "model_loaded": MODEL is not None,
        "device": DEVICE,
        "base_model": locate_base_model()
    }


@app.get("/")
async def root():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "IRCTC SLM Server Running. UI files loading..."}


if __name__ == "__main__":
    print("\n🚀 Starting IRCTC-Query SLM Server on http://localhost:8000 ...")
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
