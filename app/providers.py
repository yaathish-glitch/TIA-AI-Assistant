import httpx
from openai import AsyncOpenAI
from .config import settings

async def generate_text(message: str) -> str:
    provider = settings.llm_provider.lower()
    if provider == "openai":
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured in .env")
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        result = await client.responses.create(model=settings.openai_model, input=message)
        return result.output_text
    if provider == "ollama":
        url = settings.ollama_base_url.rstrip("/") + "/chat/completions"
        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(url, json={"model": settings.ollama_model, "messages": [{"role": "user", "content": message}], "stream": False})
            response.raise_for_status()
            return response.json()["choices"][0]["message"].get("content", "")
    raise RuntimeError(f"Unsupported provider: {provider}")

def provider_status():
    is_openai = settings.llm_provider.lower() == "openai"
    return {"provider": settings.llm_provider, "model": settings.openai_model if is_openai else settings.ollama_model, "configured": bool(settings.openai_api_key) if is_openai else True}
