from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from .config import settings
from .providers import provider_status
from .mcp_bridge import bridge
from .agent import run_openai_agent, approve_openai_tool

app = FastAPI(title="TIA AI Assistant", version="0.2.0")
ui_path = Path(__file__).parent / "static" / "index.html"

class ChatRequest(BaseModel):
    message: str

class ApprovalRequest(BaseModel):
    approval_id: str

@app.get("/", response_class=HTMLResponse)
async def home():
    return ui_path.read_text(encoding="utf-8")

@app.get("/api/status")
async def status():
    tools = await bridge.list_tools()
    return {"provider": provider_status(), "mcp_connected": bridge.session is not None,
            "mcp_tool_count": len(tools), "agent_tool_calling": settings.llm_provider.lower() == "openai"}

@app.post("/api/mcp/connect")
async def connect_mcp():
    try:
        tools = await bridge.connect(settings.tia_mcp_project, settings.tia_mcp_dotnet, settings.tia_mcp_args)
        return {"connected": True, "tools": tools}
    except Exception as exc:
        raise HTTPException(400, detail=str(exc))

@app.post("/api/mcp/disconnect")
async def disconnect_mcp():
    await bridge.disconnect()
    return {"connected": False}

@app.get("/api/mcp/tools")
async def list_tools():
    return {"tools": await bridge.list_tools()}

@app.post("/api/chat")
async def chat(req: ChatRequest):
    try:
        if settings.llm_provider.lower() != "openai":
            raise HTTPException(501, detail="Ollama MCP tool-calling is the next provider milestone; Ollama text chat is available separately.")
        return await run_openai_agent(req.message)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(400, detail=str(exc))

@app.post("/api/approval/approve")
async def approve(req: ApprovalRequest):
    try:
        return await approve_openai_tool(req.approval_id)
    except KeyError as exc:
        raise HTTPException(404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(400, detail=str(exc))
