from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from .config import settings
from .providers import generate_text, provider_status
from .mcp_bridge import McpBridge

app = FastAPI(title="TIA AI Assistant", version="0.1.0")
bridge = McpBridge()
ui_path = Path(__file__).parent / "static" / "index.html"

class ChatRequest(BaseModel):
    message: str

@app.get("/", response_class=HTMLResponse)
async def home():
    return ui_path.read_text(encoding="utf-8")

@app.get("/api/status")
async def status():
    tools = await bridge.list_tools()
    return {"provider": provider_status(), "mcp_connected": bridge.session is not None, "mcp_tool_count": len(tools)}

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
        return {"answer": await generate_text(req.message)}
    except Exception as exc:
        raise HTTPException(400, detail=str(exc))
