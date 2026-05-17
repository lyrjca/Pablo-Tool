"""
God-Mode AI Red Team Agent — Multi-Provider LLM Interface
=========================================================
Dəstəklənən providerlər:
  1. Groq      — Llama 3.3 70B (Pulsuz, sürətli)
  2. OpenRouter — 20+ pulsuz model (Llama, Gemini, Qwen, Mistral)
  3. Google Gemini — Gemini 2.0 Flash / 1.5 Pro (Pulsuz)
  4. Cerebras  — Llama 3.3 70B (Dünyanın ən sürətli inference-i, pulsuz)

İstifadə:
    provider = LLMProviderFactory.create("groq", api_key="...")
    response = await provider.chat(messages=[...])
"""

import asyncio
import json
import logging
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

import httpx

logger = logging.getLogger("redteam.llm")


# ============================================
# BAZA SINIF (Abstract Provider)
# ============================================

class BaseLLMProvider(ABC):
    """Bütün LLM providerləri üçün ortaq interfeys."""

    def __init__(self, api_key: str, model: str, temperature: float = 0.2,
                 max_tokens: int = 4096, timeout: int = 60, max_retries: int = 3):
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.max_retries = max_retries
        self._client = httpx.AsyncClient(timeout=httpx.Timeout(timeout))

    async def close(self):
        await self._client.aclose()

    @abstractmethod
    async def chat(self, messages: List[Dict[str, str]], json_mode: bool = True) -> Optional[str]:
        """Mesaj göndər və cavab al."""
        pass

    async def _retry_request(self, method, *args, **kwargs) -> Optional[httpx.Response]:
        """Retry məntiqi ilə HTTP sorğu."""
        for attempt in range(1, self.max_retries + 1):
            try:
                resp = await method(*args, **kwargs)

                if resp.status_code == 429:
                    wait = min(2 ** attempt, 30)
                    logger.warning(f"[{self.__class__.__name__}] Rate limit! {wait}s gözlənilir (cəhd {attempt})")
                    await asyncio.sleep(wait)
                    continue

                if resp.status_code >= 500:
                    logger.warning(f"[{self.__class__.__name__}] Server xətası [{resp.status_code}], yenidən sınanır...")
                    await asyncio.sleep(2)
                    continue

                return resp

            except httpx.TimeoutException:
                logger.warning(f"[{self.__class__.__name__}] Timeout (cəhd {attempt}/{self.max_retries})")
                await asyncio.sleep(2)
            except httpx.ConnectError:
                logger.error(f"[{self.__class__.__name__}] Qoşulma xətası")
                await asyncio.sleep(3)
            except Exception as e:
                logger.error(f"[{self.__class__.__name__}] Xəta: {e}")
                await asyncio.sleep(2)

        return None

    @property
    def provider_name(self) -> str:
        return self.__class__.__name__


# ============================================
# 1. GROQ PROVİDERİ
# ============================================

class GroqProvider(BaseLLMProvider):
    """
    Groq Cloud — Ultra sürətli inference.
    Pulsuz Modellər: llama-3.3-70b-versatile, llama-3.1-8b-instant, mixtral-8x7b-32768
    API Key: https://console.groq.com/keys
    """

    API_URL = "https://api.groq.com/openai/v1/chat/completions"

    # Pulsuz mövcud modellər
    FREE_MODELS = [
        "llama-3.3-70b-versatile",      # Ən güclü
        "llama-3.1-8b-instant",          # Ən sürətli
        "mixtral-8x7b-32768",            # Yaxşı balance
        "gemma2-9b-it",                  # Google Gemma
    ]

    def __init__(self, api_key: str = None, model: str = "llama-3.3-70b-versatile", **kwargs):
        super().__init__(api_key=api_key or os.getenv("GROQ_API_KEY", ""), model=model, **kwargs)
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(self.timeout),
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
        )

    async def chat(self, messages: List[Dict[str, str]], json_mode: bool = True) -> Optional[str]:
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        resp = await self._retry_request(self._client.post, self.API_URL, json=payload)
        if resp and resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"]

        if resp:
            logger.error(f"[Groq] Xəta [{resp.status_code}]: {resp.text[:200]}")
        return None


# ============================================
# 2. OPENROUTER PROVİDERİ
# ============================================

class OpenRouterProvider(BaseLLMProvider):
    """
    OpenRouter — 200+ model, bir çoxu pulsuz.
    Pulsuz Modellər (":free" suffix-li):
      - meta-llama/llama-3.3-70b-instruct:free
      - google/gemini-2.0-flash-exp:free
      - qwen/qwen-2.5-72b-instruct:free
      - mistralai/mistral-small-3.1-24b-instruct:free
      - deepseek/deepseek-chat-v3-0324:free
    API Key: https://openrouter.ai/keys
    """

    API_URL = "https://openrouter.ai/api/v1/chat/completions"

    # Pulsuz modellər siyahısı (ən güclüdən ən zəifə)
    FREE_MODELS = [
        "meta-llama/llama-3.3-70b-instruct:free",          # 70B — çox güclü
        "qwen/qwen-2.5-72b-instruct:free",                 # 72B — çox güclü
        "deepseek/deepseek-chat-v3-0324:free",              # DeepSeek V3 — pulsuz
        "google/gemini-2.0-flash-exp:free",                 # Gemini 2.0 Flash
        "mistralai/mistral-small-3.1-24b-instruct:free",    # Mistral Small
        "microsoft/phi-4-reasoning-plus:free",              # Phi-4 Reasoning
    ]

    def __init__(self, api_key: str = None, model: str = "meta-llama/llama-3.3-70b-instruct:free", **kwargs):
        super().__init__(api_key=api_key or os.getenv("OPENROUTER_API_KEY", ""), model=model, **kwargs)
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(self.timeout),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://ghostrecon-redteam.local",
                "X-Title": "GhostRecon AI Red Team Agent",
            },
        )

    async def chat(self, messages: List[Dict[str, str]], json_mode: bool = True) -> Optional[str]:
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        resp = await self._retry_request(self._client.post, self.API_URL, json=payload)
        if resp and resp.status_code == 200:
            data = resp.json()
            return data["choices"][0]["message"]["content"]

        if resp:
            logger.error(f"[OpenRouter] Xəta [{resp.status_code}]: {resp.text[:200]}")
        return None


# ============================================
# 3. GOOGLE GEMİNİ PROVİDERİ
# ============================================

class GeminiProvider(BaseLLMProvider):
    """
    Google Gemini API — Pulsuz tier.
    Pulsuz Modellər:
      - gemini-2.0-flash     (15 RPM, 1M token/dəqiqə — ƏN SƏXAVƏTLİ PULSUZ)
      - gemini-1.5-flash     (15 RPM)
      - gemini-1.5-pro       (2 RPM, amma çox güclü)
    API Key: https://aistudio.google.com/apikey
    """

    API_URL_TEMPLATE = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    FREE_MODELS = [
        "gemini-2.0-flash",       # Ən yaxşı pulsuz — sürətli və güclü
        "gemini-1.5-flash",       # Alternativ
        "gemini-1.5-pro",         # Ən güclü, amma 2 RPM limit
    ]

    def __init__(self, api_key: str = None, model: str = "gemini-2.0-flash", **kwargs):
        super().__init__(api_key=api_key or os.getenv("GOOGLE_API_KEY", ""), model=model, **kwargs)
        self._client = httpx.AsyncClient(timeout=httpx.Timeout(self.timeout))

    async def chat(self, messages: List[Dict[str, str]], json_mode: bool = True) -> Optional[str]:
        # OpenAI format → Gemini format çevrilməsi
        gemini_contents = []
        system_instruction = None

        for msg in messages:
            if msg["role"] == "system":
                system_instruction = msg["content"]
            elif msg["role"] == "user":
                gemini_contents.append({"role": "user", "parts": [{"text": msg["content"]}]})
            elif msg["role"] == "assistant":
                gemini_contents.append({"role": "model", "parts": [{"text": msg["content"]}]})

        payload = {
            "contents": gemini_contents,
            "generationConfig": {
                "temperature": self.temperature,
                "maxOutputTokens": self.max_tokens,
            },
        }

        if system_instruction:
            payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}

        if json_mode:
            payload["generationConfig"]["responseMimeType"] = "application/json"

        url = self.API_URL_TEMPLATE.format(model=self.model)
        resp = await self._retry_request(
            self._client.post, url, json=payload, params={"key": self.api_key}
        )

        if resp and resp.status_code == 200:
            data = resp.json()
            try:
                return data["candidates"][0]["content"]["parts"][0]["text"]
            except (KeyError, IndexError) as e:
                logger.error(f"[Gemini] Cavab formatı xətası: {e}")
                return None

        if resp:
            logger.error(f"[Gemini] Xəta [{resp.status_code}]: {resp.text[:200]}")
        return None


# ============================================
# 4. CEREBRAS PROVİDERİ
# ============================================

class CerebrasProvider(BaseLLMProvider):
    """
    Cerebras Inference — Dünyanın ən sürətli AI inference platforması.
    ~2000 token/saniyə sürət! Pulsuz.
    Pulsuz Modellər:
      - llama-3.3-70b    (ən güclü)
      - llama-3.1-8b     (ən sürətli)
    API Key: https://cloud.cerebras.ai/
    """

    API_URL = "https://api.cerebras.ai/v1/chat/completions"

    FREE_MODELS = [
        "llama-3.3-70b",       # Ən güclü
        "llama-3.1-8b",        # Ən sürətli
    ]

    def __init__(self, api_key: str = None, model: str = "llama-3.3-70b", **kwargs):
        super().__init__(api_key=api_key or os.getenv("CEREBRAS_API_KEY", ""), model=model, **kwargs)
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(self.timeout),
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
        )

    async def chat(self, messages: List[Dict[str, str]], json_mode: bool = True) -> Optional[str]:
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        resp = await self._retry_request(self._client.post, self.API_URL, json=payload)
        if resp and resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"]

        if resp:
            logger.error(f"[Cerebras] Xəta [{resp.status_code}]: {resp.text[:200]}")
        return None


# ============================================
# FABRİKA (Provider Yaradıcı)
# ============================================

# Bütün dəstəklənən providerlər
PROVIDERS = {
    "groq": GroqProvider,
    "openrouter": OpenRouterProvider,
    "gemini": GeminiProvider,
    "google": GeminiProvider,           # alias
    "cerebras": CerebrasProvider,
}


class LLMProviderFactory:
    """Provider yaratmaq üçün fabrika metodu."""

    @staticmethod
    def create(provider_name: str, **kwargs) -> BaseLLMProvider:
        """
        Provider yarat.
        Args:
            provider_name: "groq", "openrouter", "gemini", "cerebras"
            **kwargs: api_key, model, temperature, max_tokens, timeout
        """
        provider_name = provider_name.lower().strip()
        cls = PROVIDERS.get(provider_name)
        if not cls:
            raise ValueError(
                f"Tanınmayan provider: '{provider_name}'. "
                f"Dəstəklənən: {list(PROVIDERS.keys())}"
            )
        provider = cls(**kwargs)
        logger.info(f"LLM Provider: {provider.provider_name} | Model: {provider.model}")
        return provider

    @staticmethod
    def list_providers() -> Dict[str, List[str]]:
        """Bütün providerləri və pulsuz modellərini siyahıla."""
        result = {}
        for name, cls in PROVIDERS.items():
            if name in result.values():
                continue
            result[name] = {
                "class": cls.__name__,
                "free_models": getattr(cls, "FREE_MODELS", []),
                "api_key_env": {
                    "groq": "GROQ_API_KEY",
                    "openrouter": "OPENROUTER_API_KEY",
                    "gemini": "GOOGLE_API_KEY",
                    "google": "GOOGLE_API_KEY",
                    "cerebras": "CEREBRAS_API_KEY",
                }.get(name, ""),
            }
        return result


# ============================================
# FALLBACK ZƏNCİRİ
# ============================================

class FallbackChain:
    """
    Birincisi uğursuz olarsa, avtomatik olaraq növbəti providerə keçir.
    İstifadə:
        chain = FallbackChain([
            GroqProvider(api_key="..."),
            GeminiProvider(api_key="..."),
            OpenRouterProvider(api_key="..."),
        ])
        response = await chain.chat(messages)
    """

    def __init__(self, providers: List[BaseLLMProvider]):
        self.providers = providers
        self._current_index = 0
        logger.info(f"Fallback zənciri: {[p.provider_name for p in providers]}")

    async def chat(self, messages: List[Dict[str, str]], json_mode: bool = True) -> Optional[str]:
        """Birinci providerdən başla, uğursuz olarsa növbətiyə keç."""
        for i, provider in enumerate(self.providers):
            try:
                result = await provider.chat(messages, json_mode=json_mode)
                if result:
                    if i != self._current_index:
                        logger.warning(f"Fallback aktivləşdi: {self.providers[self._current_index].provider_name} → {provider.provider_name}")
                        self._current_index = i
                    return result
            except Exception as e:
                logger.warning(f"[{provider.provider_name}] uğursuz: {e}, növbəti providerə keçilir...")
                continue

        logger.error("Bütün providerlər uğursuz oldu!")
        return None

    async def close(self):
        for p in self.providers:
            await p.close()

    @property
    def provider_name(self) -> str:
        return f"FallbackChain({', '.join(p.provider_name for p in self.providers)})"

    @property
    def model(self) -> str:
        return self.providers[self._current_index].model if self.providers else "unknown"

