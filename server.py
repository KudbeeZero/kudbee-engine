#!/usr/bin/env python3
"""Kudbee model server — multi-profile, hot-swap, for kudbee-music's Lightning adapter.

Two endpoints:
  POST /predict         -> JSON {"output": "..."}          (the kudbee-music contract)
  POST /predict_stream  -> streamed {"chunk": "..."} lines, token-by-token (Kudbee CLI)

Body: {"prompt": "...", "profile": "<optional>"}. Omitting 'profile' uses the
active profile from kudbee.toml, so the existing kudbee-music client (which sends
only 'prompt') is unaffected — its /predict contract is preserved exactly.

Profiles (kudbee.toml [profiles.*]) each pin a model + system prompt + gen params;
one model is resident at a time and hot-swaps on demand.

Auth: every request must carry `Authorization: Bearer <LYRIC_SERVER_TOKEN>`.
"""

import os
import threading

import torch
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

import litserve as ls

import kudbee_config as cfg

# ---- hot-swap model manager -------------------------------------------------
# ONE model is resident per worker at a time. When a request targets a profile
# whose model differs from what's loaded, we unload the current model, free VRAM,
# and load the new one (~30s from local HF cache). Generation params + system
# prompt are read from config PER REQUEST, so tweaks to a resident profile apply
# with no reload; only changing a profile's *model* triggers a swap.
#
# NOTE: LitServe runs each LitAPI in its own worker *process*, so each worker
# manages its own resident model independently (they don't share these globals).


class ModelManager:
    def __init__(self, device):
        self.device = device
        self._lock = threading.Lock()
        self.model_id = None
        self.tokenizer = None
        self.model = None

    def _unload(self):
        if self.model is not None:
            del self.model
            self.model = None
        self.tokenizer = None
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.synchronize()

    def ensure(self, model_id):
        """Load `model_id` if it isn't the currently resident one. Returns
        (tokenizer, model). Thread-safe; swap is serialized."""
        with self._lock:
            if self.model_id == model_id and self.model is not None:
                return self.tokenizer, self.model
            # swap
            if self.model is not None:
                print(f"[kudbee] swapping model: {self.model_id} -> {model_id}", flush=True)
                self._unload()
            print(f"[kudbee] loading model: {model_id}", flush=True)
            tok = AutoTokenizer.from_pretrained(model_id)
            model = AutoModelForCausalLM.from_pretrained(
                model_id, dtype=torch.bfloat16, device_map=self.device
            )
            model.eval()
            self.tokenizer, self.model, self.model_id = tok, model, model_id
            print(f"[kudbee] resident model is now: {model_id}", flush=True)
            return self.tokenizer, self.model


def resolve_profile(request):
    """Pick the profile for this request: explicit body 'profile', else active.
    Returns (profile_name, model_id). Unknown names fall back to active."""
    name = None
    if isinstance(request, dict):
        name = request.get("profile")
    names = cfg.profile_names()
    if name not in names:
        name = cfg.active_profile_name()
    return name, cfg.model_id(name)


def build_inputs(tokenizer, model, prompt, profile):
    messages = [
        {"role": "system", "content": cfg.system_prompt(profile)},
        {"role": "user", "content": prompt},
    ]
    text = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    return tokenizer(text, return_tensors="pt").to(model.device)


class BearerAuthMiddleware(BaseHTTPMiddleware):
    """Rejects any request whose Authorization header isn't `Bearer <token>`."""

    def __init__(self, app, token: str):
        super().__init__(app)
        self._expected = f"Bearer {token}"

    async def dispatch(self, request: Request, call_next):
        # /health is a liveness probe (returns no data) — exempt it so monitors
        # can check the server WITHOUT triggering a full GPU generation.
        if request.url.path == "/health":
            return await call_next(request)
        if request.headers.get("authorization") != self._expected:
            return JSONResponse({"detail": "unauthorized"}, status_code=401)
        return await call_next(request)


def _decode(request):
    """Shared request decode: validate prompt, resolve profile, ensure model."""
    prompt = request.get("prompt", "") if isinstance(request, dict) else ""
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("missing or empty 'prompt' field")
    profile, mid = resolve_profile(request)
    return {"prompt": prompt, "profile": profile, "model_id": mid}


class LyricAPI(ls.LitAPI):
    """Non-streaming endpoint — the exact kudbee-music contract (adds optional
    'profile' in the body; omitting it uses the active profile, so the existing
    client is unaffected)."""

    def setup(self, device):
        self.mgr = ModelManager(device)

    def decode_request(self, request):
        return _decode(request)

    def predict(self, req):
        tok, model = self.mgr.ensure(req["model_id"])
        inputs = build_inputs(tok, model, req["prompt"], req["profile"])
        with torch.no_grad():
            output_ids = model.generate(**inputs, **cfg.gen_kwargs(req["profile"]))
        generated = output_ids[0][inputs["input_ids"].shape[1] :]
        return tok.decode(generated, skip_special_tokens=True)

    def encode_response(self, output):
        return {"output": output}


class LyricStreamAPI(ls.LitAPI):
    """Streaming endpoint — yields decoded text token-by-token for the CLI."""

    def setup(self, device):
        self.mgr = ModelManager(device)

    def decode_request(self, request):
        return _decode(request)

    def predict(self, req):
        tok, model = self.mgr.ensure(req["model_id"])
        inputs = build_inputs(tok, model, req["prompt"], req["profile"])
        streamer = TextIteratorStreamer(
            tok, skip_prompt=True, skip_special_tokens=True
        )
        gen_thread = threading.Thread(
            target=model.generate,
            kwargs=dict(**inputs, **cfg.gen_kwargs(req["profile"]), streamer=streamer),
        )
        gen_thread.start()
        for chunk in streamer:
            if chunk:
                yield chunk
        gen_thread.join()

    def encode_response(self, chunks):
        for chunk in chunks:
            yield {"chunk": chunk}


if __name__ == "__main__":
    token = os.environ.get("LYRIC_SERVER_TOKEN")
    if not token:
        raise SystemExit("LYRIC_SERVER_TOKEN environment variable must be set")

    predict_api = LyricAPI(api_path="/predict")
    stream_api = LyricStreamAPI(api_path="/predict_stream", stream=True)

    server = ls.LitServer(
        [predict_api, stream_api],
        accelerator="cuda",
        middlewares=[(BearerAuthMiddleware, {"token": token})],
    )
    server.run(port=8000)
