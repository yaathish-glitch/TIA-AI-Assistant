# TIA AI Assistant

A local AI chat interface for your Siemens TIA Portal MCP server.

## Development milestone 0.2

- FastAPI backend and browser chat interface.
- Starts your existing .NET MCP server over STDIO and discovers its tools.
- OpenAI Responses API function calling: the model can select tools using their MCP schemas.
- Read-only tools are eligible for automatic execution using conservative name/description heuristics.
- Write or unclassified tools pause for explicit approval in the UI.
- Ollama-compatible local models can call discovered MCP tools through the OpenAI-compatible chat-completions endpoint (the selected model must support tool calling).
- Binds to localhost by default.

## Windows setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`:
- Set `TIA_MCP_PROJECT` to the full path of your `TiaMcpServer.csproj`.
- Set `OPENAI_API_KEY` for cloud model use.
- Choose a model available to your OpenAI API project in `OPENAI_MODEL`.

Start the application:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8765 --reload
```

Open http://127.0.0.1:8765, connect the MCP server, then ask a read-only question first (for example, list the available screens). Write or unclassified actions display an approval card before execution.

## Model providers

**OpenAI cloud:** `LLM_PROVIDER=openai`, `OPENAI_API_KEY`, and `OPENAI_MODEL`. API usage is billed separately from ChatGPT subscriptions.

**Ollama local:** `LLM_PROVIDER=ollama`, `OLLAMA_BASE_URL`, and `OLLAMA_MODEL`. The app sends MCP tool schemas to Ollama's OpenAI-compatible endpoint. Use a model that supports tool calling; model behavior and schema adherence vary. Ollama runs locally, but model inference may be slower on machines with limited VRAM.

## Safety

- Keep `.env` private; never commit API keys.
- Do not expose this app or the MCP server to the public internet.
- The read/write classifier is heuristic, not a formal security boundary. Review tool descriptions and behavior before using this against a production engineering project.
- Review every proposed write operation. Do not use this app for safety functions, emergency stops, interlocks, or unattended machine control.
- Test against a backed-up, non-production TIA Portal project first.
