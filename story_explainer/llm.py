"""Provider-agnostic LLM client.

Supports Groq and Gemini (both have free tiers), with a deterministic mock
fallback so the pipeline runs end-to-end without any API key.
"""
import json
import time
import requests

from . import config


class LLMClient:
    def __init__(self, provider: str | None = None):
        self.provider = provider or config.resolve_provider()
        print(f"[LLM] provider = {self.provider}")

    def complete(self, prompt: str, *, system: str | None = None, json_mode: bool = False) -> str:
        if self.provider == "groq":
            return self._groq(prompt, system, json_mode)
        if self.provider == "gemini":
            return self._gemini(prompt, system, json_mode)
        if self.provider == "ollama":
            return self._ollama(prompt, system)
        return self._mock(prompt, json_mode)

    def complete_json(self, prompt: str, *, system: str | None = None) -> dict:
        raw = self.complete(prompt, system=system, json_mode=True)
        return _extract_json(raw)

    # --- providers -------------------------------------------------------
    def _groq(self, prompt, system, json_mode):
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        body = {"model": config.GROQ_MODEL, "messages": messages, "temperature": 0.7}
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        try:
            r = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
                json=body,
                timeout=120,
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:  # noqa: BLE001
            print(f"[LLM] Groq error: {e} -> falling back to mock")
            return self._mock(prompt, json_mode)

    def _gemini(self, prompt, system, json_mode):
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{config.GEMINI_MODEL}:generateContent?key={config.GEMINI_API_KEY}"
        )
        gen_cfg = {"temperature": 0.7}
        if json_mode:
            gen_cfg["response_mime_type"] = "application/json"
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": gen_cfg,
        }
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        try:
            r = requests.post(url, json=body, timeout=120)
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:  # noqa: BLE001
            print(f"[LLM] Gemini error: {e} -> falling back to mock")
            return self._mock(prompt, json_mode)

    def _ollama(self, prompt, system):
        try:
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            r = requests.post(
                f"{config.OLLAMA_BASE_URL}/api/chat",
                json={"model": config.OLLAMA_MODEL, "messages": messages, "stream": False},
                timeout=300,
            )
            r.raise_for_status()
            return r.json()["message"]["content"]
        except Exception as e:  # noqa: BLE001
            print(f"[LLM] Ollama error: {e} -> falling back to mock")
            return self._mock(prompt, False)

    def _mock(self, prompt, json_mode):
        if json_mode:
            return json.dumps({
                "master_article_title": "Mock Title (no LLM key set)",
                "storyboard_nodes": [
                    {
                        "node_id": 1, "act": 1, "visual_intent": "TITLE_CARD",
                        "concept_anchor": "Why this idea matters",
                        "diagram_reference": None,
                        "slide_text": "The big idea, in one line",
                        "audio_script": "Imagine you're trying to teach a computer to understand the world. That's the puzzle this paper tackles, and the trick they found is surprisingly elegant.",
                        "reference_ids": [],
                    },
                    {
                        "node_id": 2, "act": 2, "visual_intent": "CONCEPT",
                        "concept_anchor": "The core mechanism",
                        "diagram_reference": None,
                        "slide_text": "How it actually works",
                        "audio_script": "Here's where it gets interesting. Instead of doing the obvious thing, they flip the problem around.",
                        "reference_ids": [],
                    },
                    {
                        "node_id": 3, "act": 3, "visual_intent": "TAKEAWAY",
                        "concept_anchor": "What you should remember",
                        "diagram_reference": None,
                        "slide_text": "The takeaway",
                        "audio_script": "So if you remember one thing, remember this: small changes in how we frame a problem can unlock big gains.",
                        "reference_ids": [],
                    },
                ],
            })
        return "Mock LLM response (set GROQ_API_KEY or GEMINI_API_KEY for real output)."


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        text = text[start:end + 1]
    return json.loads(text)
