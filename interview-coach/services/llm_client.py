"""Single entry point for LLM calls via Hugging Face Inference Providers.

Tries the primary hosted model first, then the fallback hosted model. No local models.
"""
import json
import re
from typing import Callable, TypeVar

import requests
from pydantic import BaseModel, ValidationError

from services import config

T = TypeVar("T", bound=BaseModel)
TIMEOUT = 90
HF_CHAT_URL = f"{config.HF_ROUTER}/chat/completions"


class LLMUnavailable(Exception):
    pass


class NetworkBlocked(requests.RequestException):
    pass


last_error = ""


def auth_headers() -> dict:
    return {"Authorization": f"Bearer {config.hf_token()}"}


def check_response(r: requests.Response) -> None:
    """Raise NetworkBlocked if a proxy/firewall answered instead of Hugging Face."""
    ctype = r.headers.get("content-type", "")
    if r.ok and ("huggingface.co" not in r.url or "html" in ctype):
        raise NetworkBlocked("Hugging Face is blocked on this network (a firewall returned a web page).")
    r.raise_for_status()


def _hf_chat(model: str) -> Callable[[str, str], str]:
    def call(prompt: str, system: str) -> str:
        body = {
            "model": model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": prompt}],
            "temperature": 0.4,
            "max_tokens": 2000,
            "response_format": {"type": "json_object"},
        }
        r = requests.post(HF_CHAT_URL, headers=auth_headers(), json=body, timeout=TIMEOUT)
        if 400 <= r.status_code < 500:
            # Some providers reject response_format; retry once with plain prompting.
            body.pop("response_format")
            r = requests.post(HF_CHAT_URL, headers=auth_headers(), json=body, timeout=TIMEOUT)
        check_response(r)
        return r.json()["choices"][0]["message"]["content"]
    return call


def short_name(model: str) -> str:
    return model.split("/")[-1]


def providers() -> list[tuple[str, Callable[[str, str], str]]]:
    if not config.hf_token():
        return []
    models = dict.fromkeys([config.hf_model(), config.hf_fallback_model()])
    return [(short_name(m), _hf_chat(m)) for m in models]


def extract_json(text: str):
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fence:
        text = fence.group(1)
    start = min([i for i in (text.find("{"), text.find("[")) if i != -1], default=0)
    end = max(text.rfind("}"), text.rfind("]"))
    return json.loads(text[start:end + 1] if end > start else text[start:])


def generate(prompt: str, system: str, model: type[T], attempts: int = 2) -> tuple[T, str]:
    """Return (validated object, model name). Raises LLMUnavailable if all fail."""
    global last_error
    errors = []
    for name, call in providers():
        for _ in range(attempts):
            try:
                result = model.model_validate(extract_json(call(prompt, system)))
                last_error = ""
                return result, name
            except NetworkBlocked as e:
                last_error = str(e)
                raise LLMUnavailable(last_error) from e
            except (ValidationError, ValueError, KeyError, IndexError) as e:
                errors.append(f"{name}: bad output ({e.__class__.__name__})")
            except requests.RequestException as e:
                errors.append(f"{name}: {e}")
                break
    last_error = "; ".join(errors) if errors else ""
    raise LLMUnavailable(last_error or "No HF_TOKEN configured")
