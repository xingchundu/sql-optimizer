"""
LLM 服务层 - Ollama 流式调用
默认模型: deepseek-r1:1.5b
"""

import httpx
import json
from typing import AsyncGenerator, List, Dict

OLLAMA_BASE = "http://localhost:11434"
DEFAULT_MODEL = "deepseek-r1:1.5b"


async def stream_chat(
    messages: List[Dict],
    model: str = DEFAULT_MODEL,
    temperature: float = 0.2,
    num_predict: int = 4096,
) -> AsyncGenerator[str, None]:
    """
    流式调用 Ollama /api/chat
    """
    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": {
            "temperature": temperature,
            "num_predict": num_predict,
            "top_p": 0.9,
        },
    }

    async with httpx.AsyncClient(timeout=180.0) as client:
        async with client.stream(
            "POST",
            f"{OLLAMA_BASE}/api/chat",
            json=payload,
            headers={"Content-Type": "application/json"},
        ) as resp:
            if resp.status_code != 200:
                error_body = await resp.aread()
                raise RuntimeError(
                    f"Ollama 返回错误 {resp.status_code}: {error_body.decode()[:200]}"
                )

            async for line in resp.aiter_lines():
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    content = data.get("message", {}).get("content", "")
                    if content:
                        yield content
                    if data.get("done"):
                        return
                except json.JSONDecodeError:
                    continue


async def list_ollama_models() -> Dict:
    """获取 Ollama 已安装模型列表"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{OLLAMA_BASE}/api/tags")
            if resp.status_code == 200:
                data = resp.json()
                models = [m["name"] for m in data.get("models", [])]
                return {"ok": True, "models": models}
            return {"ok": False, "models": [], "error": f"HTTP {resp.status_code}"}
    except Exception as e:
        return {"ok": False, "models": [DEFAULT_MODEL], "error": str(e)}


async def check_ollama_alive() -> bool:
    """检查 Ollama 服务是否在线"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{OLLAMA_BASE}/")
            return resp.status_code == 200
    except Exception:
        return False
