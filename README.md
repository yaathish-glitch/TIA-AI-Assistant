# TIA AI Assistant

A local browser-based AI assistant for your existing Siemens TIA Portal MCP server. The active application backend is **C# / ASP.NET Core on .NET 10**. No Python installation is required.

## Current implementation

- ASP.NET Core web application and browser chat UI.
- Built-in AI Router with a configurable model registry, task-aware candidate ordering, provider cooldowns and automatic failover.
- Uses your locally installed Ollama model by default: `qwen3:4b`; it remains the local fallback.
- Connects to Ollama through its local OpenAI-compatible API at `http://localhost:11434/v1`; no cloud API key is required for local use.
- Can route to multiple OpenAI-compatible cloud providers when configured, using each provider's own API key setting.
- The application imposes no daily or per-minute request quota. Provider rate limits are handled with cooldown and fallback to another eligible model.
- The router does not automatically discover whether an arbitrary endpoint is free. Only add endpoints/models whose free pricing and provider terms you have verified; never set a paid model as an enabled fallback.
- Official MCP C# SDK launches your existing .NET TIA MCP server over STDIO.
- Discovers MCP tools and exposes their JSON schemas to the local model for tool calling.
- Image attachments in chat (PNG, JPEG, WebP and GIF; up to 8 MB). Image understanding requires a vision-capable Ollama model; `qwen3:4b` is text-only.
- Read-only tools may execute automatically; write or unclassified tools require explicit approval.
- Localhost binding by default.

## Requirements

- .NET 10 SDK
- Ollama installed and running
- `qwen3:4b` pulled in Ollama
- Your existing TIA Portal MCP server and its dependencies

## Windows setup

Open PowerShell in the repository root:

```powershell
ollama list
ollama ps
Copy-Item src\TiaAiAssistant.Web\appsettings.Local.example.json src\TiaAiAssistant.Web\appsettings.Local.json
notepad src\TiaAiAssistant.Web\appsettings.Local.json
```

Edit `appsettings.Local.json` and set `TIA_MCP_PROJECT` to the actual full path of your existing `TiaMcpServer.csproj`. The default local model settings are:

- `LLM_PROVIDER`: `ollama`
- `OLLAMA_BASE_URL`: `http://localhost:11434/v1`
- `OLLAMA_MODEL`: `qwen3:4b`

No API key is needed for local Ollama. The local settings file is git-ignored. `AI_ROUTER:Models` is the model registry. Add cloud model entries there with an OpenAI-compatible `BaseUrl`, exact model ID, `ApiKeySetting` (the configuration/environment-variable name containing its key), capability flags and priority. Set `Enabled` only after verifying the provider's current free-tier terms and exact model pricing. The app does not impose request quotas; provider limits still apply.

Restore, build and run:

```powershell
dotnet restore .\TIA-AI-Assistant.sln
dotnet build .\TIA-AI-Assistant.sln
dotnet run --project .\src\TiaAiAssistant.Web\TiaAiAssistant.Web.csproj
```

Open http://127.0.0.1:8765, click **Connect MCP server**, then test with a read-only request such as listing available screens. Keep Ollama running in the background.

## Safety notes

- The app starts the MCP server as a child process over STDIO; do not start a second copy manually.
- Keep the app bound to localhost. Do not expose it to the public internet.
- The read/write classifier is heuristic, not a formal security boundary. Review actual tool names/descriptions and test against a backed-up, non-production TIA project.
- Approval is required for tools classified as write or unclassified. Reject any action whose tool name or arguments are unexpected.
- Never use this assistant for safety functions, emergency stops, interlocks, or unattended machine control.

## Optional cloud providers

The code retains optional Groq and OpenAI provider support, but the default configuration is local Ollama. Cloud providers are not contacted when `LLM_PROVIDER=ollama`.

## Legacy scaffold

The original Python prototype files are retained temporarily for reference only. They are not required to build or run the .NET application. The active project is `src/TiaAiAssistant.Web`.
