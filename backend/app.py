"""
SQL 优化 Agent - 后端服务
支持 Oracle / PostgreSQL / MySQL + Ollama 本地 LLM
"""

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import json
import uuid
from pathlib import Path

app = FastAPI(title="SQL Optimizer Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 内存会话存储  {session_id: [messages]}
sessions: dict = {}


# ── 静态文件 ──────────────────────────────────────────────
@app.get("/")
async def root():
    html_path = Path(__file__).parent.parent / "frontend" / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


# ── API: 测试数据库连接 ────────────────────────────────────
@app.post("/api/connect")
async def test_connection(request: Request):
    data = await request.json()
    from db_service import test_db_connection
    return test_db_connection(data)


# ── API: 获取表结构 ───────────────────────────────────────
@app.post("/api/schema")
async def get_schema(request: Request):
    data = await request.json()
    from db_service import get_table_schema
    return get_table_schema(data["config"], data["sql"])


# ── API: 执行 EXPLAIN ─────────────────────────────────────
@app.post("/api/explain")
async def explain_sql(request: Request):
    data = await request.json()
    from db_service import run_explain
    return run_explain(data["config"], data["sql"])


# ── API: 开始优化（SSE 流式） ─────────────────────────────
@app.post("/api/optimize")
async def optimize_sql(request: Request):
    data = await request.json()
    session_id = data.get("session_id") or str(uuid.uuid4())
    db_config = data.get("config", {})
    sql = data.get("sql", "")
    user_question = data.get("question", "请优化这条 SQL，给出详细建议")

    from db_service import get_table_schema, run_explain
    from llm_service import stream_chat
    from prompt_builder import build_optimize_prompt, SYSTEM_PROMPT

    # 自动拉取 Schema 和执行计划
    schema_info = get_table_schema(db_config, sql) if db_config.get("host") else {"schema": ""}
    explain_info = run_explain(db_config, sql) if db_config.get("host") else {"result": ""}

    prompt = build_optimize_prompt(
        sql=sql,
        schema=schema_info.get("schema", ""),
        explain=explain_info.get("result", ""),
        db_type=db_config.get("type", "Oracle"),
        user_question=user_question,
    )

    # 初始化或复用会话
    if session_id not in sessions:
        sessions[session_id] = [{"role": "system", "content": SYSTEM_PROMPT}]

    sessions[session_id].append({"role": "user", "content": prompt})

    async def event_stream():
        full_reply = ""
        try:
            async for chunk in stream_chat(sessions[session_id]):
                full_reply += chunk
                yield f"data: {json.dumps({'text': chunk, 'session_id': session_id})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        finally:
            if full_reply:
                sessions[session_id].append({"role": "assistant", "content": full_reply})
            yield f"data: {json.dumps({'done': True, 'session_id': session_id})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# ── API: 多轮追问（SSE 流式） ─────────────────────────────
@app.post("/api/chat")
async def chat(request: Request):
    data = await request.json()
    session_id = data.get("session_id")
    message = data.get("message", "")

    from llm_service import stream_chat
    from prompt_builder import SYSTEM_PROMPT

    if not session_id or session_id not in sessions:
        session_id = str(uuid.uuid4())
        sessions[session_id] = [{"role": "system", "content": SYSTEM_PROMPT}]

    sessions[session_id].append({"role": "user", "content": message})

    async def event_stream():
        full_reply = ""
        try:
            async for chunk in stream_chat(sessions[session_id]):
                full_reply += chunk
                yield f"data: {json.dumps({'text': chunk})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        finally:
            if full_reply:
                sessions[session_id].append({"role": "assistant", "content": full_reply})
            yield f"data: {json.dumps({'done': True})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# ── API: 清空会话 ─────────────────────────────────────────
@app.delete("/api/session/{session_id}")
async def clear_session(session_id: str):
    sessions.pop(session_id, None)
    return {"ok": True}


# ── API: 获取 Ollama 可用模型 ─────────────────────────────
@app.get("/api/models")
async def list_models():
    from llm_service import list_ollama_models
    return await list_ollama_models()


# ── API: 健康检查 ─────────────────────────────────────────
@app.get("/api/health")
async def health():
    return {"status": "ok", "sessions": len(sessions)}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
