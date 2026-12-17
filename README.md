# TIA AI Assistant

A local chat interface scaffold for Siemens TIA Portal MCP, with selectable cloud and local LLM providers.

## Architecture
- FastAPI backend and browser chat UI
- Python MCP client launches the existing C# MCP server over STDIO
- OpenAI Responses API cloud provider
- Ollama local provider using an OpenAI-compatible endpoint
- Local-only binding by default (`127.0.0.1`)

## Windows setup
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env: set TIA_MCP_PROJECT and provider settings
uvicorn app.main:app --host 127.0.0.1 --port 8765 --reload
```
Open http://127.0.0.1:8765

## Providers
Set `LLM_PROVIDER=openai`, `OPENAI_API_KEY`, and `OPENAI_MODEL` for cloud inference. API use is billed separately from a ChatGPT subscription.

Set `LLM_PROVIDER=ollama`, `OLLAMA_BASE_URL`, and `OLLAMA_MODEL` for local inference through Ollama. Select a model with tool-calling support appropriate to your hardware.

## Safety and current scope
This is an initial scaffold. It currently supports provider text chat and MCP server connection/tool discovery. It does **not** yet pass MCP tools into the LLM or execute tool calls. That is intentional until the real TIA tool schemas are reviewed and read/write tools are classified. Keep `.env` private and do not expose this app to the public internet. This is not a safety-rated control system.