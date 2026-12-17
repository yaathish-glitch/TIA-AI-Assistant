# TIA AI Assistant

A local browser-based AI assistant for your existing Siemens TIA Portal MCP server. The active application backend is **C# / ASP.NET Core on .NET 10**. No Python installation is required.

## Current implementation

- ASP.NET Core web application and browser chat UI.
- Built-in AI Router with a configurable model registry, task-aware candidate ordering, provider cooldowns and automatic failover.
- Uses cloud-hosted models only through the built-in AI Router. Local Ollama is not used.
- Connects to configured cloud providers through their OpenAI-compatible APIs; provider API keys are required.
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

Open http://127.0.0.1:8765, click **Connect MCP server**, then test with a read-only request such as listing available screens. Ensure the configured cloud API key is valid and the provider's free-tier limits allow the request.

## Safety notes

- The app starts the MCP server as a child process over STDIO; do not start a second copy manually.
- Keep the app bound to localhost. Do not expose it to the public internet.
- The read/write classifier is heuristic, not a formal security boundary. Review actual tool names/descriptions and test against a backed-up, non-production TIA project.
- Approval is required for tools classified as write or unclassified. Reject any action whose tool name or arguments are unexpected.
- Never use this assistant for safety functions, emergency stops, interlocks, or unattended machine control.

## Cloud model pool (Groq free tier)

The application now loads three Groq-hosted model entries automatically when no custom `AI_ROUTER:Models` list is supplied. The router uses only configured cloud models:

- `qwen/qwen3.8-27b`
- `openai/gpt-oss-120b`
- `openai/gpt-oss-20b`

Groq documents tool calling for these models and provides an OpenAI-compatible API. Its free Developer access has provider-defined request/token limits; the application adds no separate request quota. Check the current limits for your Groq organization in its console. See Groq's official [rate-limit documentation](https://console.groq.com/docs/rate-limits) and [tool-use support](https://console.groq.com/docs/tool-use/overview).

To enable the cloud pool:

1. Create a GroqCloud account and generate an API key (free Developer access is subject to Groq's published rate limits).
2. Open `src\\TiaAiAssistant.Web\\appsettings.Local.json` (not the `.example.json` file).
3. Add `GROQ_API_KEY` with your key. Do not commit this file or share the key. The key must be a top-level setting, not inside `AI_ROUTER`.
4. Copy the `AI_ROUTER:Models` array from `appsettings.Local.example.json` into your local file, replacing the old array. Keep your existing `TIA_MCP_PROJECT` path.
5. Restart the app. The router tries the configured Groq models by priority. If every cloud model is unavailable or rate-limited, the request fails with provider diagnostics; it does not fall back to a local model.

Example secret setting:

```json
"GROQ_API_KEY": "your-real-key-here"
```

The application never switches to a different provider or model outside the configured cloud allowlist. Local Ollama entries in older local configuration files are ignored. Groq model pricing and free-tier quotas can change; the `IsFree` flag is only your local allowlist and is not live billing verification. Check the provider's current pricing and Developer Plan limits before use. Do not add credits or enable paid billing if you require zero-cost usage. Additional providers can be added to `AI_ROUTER:Models` when their OpenAI-compatible endpoint, tool-calling support and free access have been verified.

## Legacy scaffold

The original Python prototype files are retained temporarily for reference only. They are not required to build or run the .NET application. The active project is `src/TiaAiAssistant.Web`.
