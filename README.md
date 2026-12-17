# TIA AI Assistant

A local browser-based AI assistant for your existing Siemens TIA Portal MCP server. The active application backend is **C# / ASP.NET Core on .NET 10**. No Python installation is required.

## Current .NET implementation

- ASP.NET Core web application and browser chat UI.
- Official MCP C# SDK launches your existing .NET TIA MCP server over STDIO.
- Discovers MCP tools and exposes their JSON schemas to the selected model.
- OpenAI Responses API function calling, Groq OpenAI-compatible chat-completions tool calling, and Ollama local chat-completions tool calling.
- Image attachments in chat (PNG, JPEG, WebP and GIF; up to 8 MB). Image understanding depends on the selected model supporting vision; use a vision-capable Groq/OpenAI model.
- Read-only tools may execute automatically; write or unclassified tools require explicit approval.
- Localhost binding by default.

## Requirements

- .NET 10 SDK
- Your existing TIA Portal MCP server and its dependencies
- For cloud mode: a Groq API key (free-tier limits apply) or OpenAI API key (billed separately from ChatGPT subscriptions)
- For local mode: Ollama installed and a tool-capable model downloaded

## Windows setup

Open PowerShell in the repository root:

```powershell
dotnet --version
Copy-Item src\TiaAiAssistant.Web\appsettings.Local.example.json src\TiaAiAssistant.Web\appsettings.Local.json
notepad src\TiaAiAssistant.Web\appsettings.Local.json
```

Edit `appsettings.Local.json`:
- `LLM_PROVIDER`: `groq`, `openai` or `ollama` (the example defaults to `groq`)
- `GROQ_API_KEY` and `GROQ_MODEL`: Groq API key and a vision-capable, tool-capable model available to your account
- `OPENAI_API_KEY`: your private API key for OpenAI mode
- `OPENAI_MODEL`: model available to your API project
- `OLLAMA_BASE_URL` and `OLLAMA_MODEL`: local Ollama endpoint and tool-capable model
- `TIA_MCP_PROJECT`: full path to your existing `TiaMcpServer.csproj`
- `TIA_MCP_DOTNET`: normally `dotnet`
- `TIA_MCP_ARGS`: normally `--access-mode read-write`

The local settings file is git-ignored. Do not commit API keys.

Restore and run:

```powershell
dotnet restore .\TIA-AI-Assistant.sln
dotnet run --project .\src\TiaAiAssistant.Web\TiaAiAssistant.Web.csproj
```

Open http://127.0.0.1:8765, click **Connect MCP server**, then test with a read-only request such as listing available screens. Use the **＋ Image** button to attach a screenshot, HMI image or diagram for visual analysis.

## Safety notes

- The app starts the MCP server as a child process over STDIO; do not start a second copy manually.
- Keep the app bound to localhost. Do not expose it to the public internet.
- The read/write classifier is heuristic, not a formal security boundary. Review actual tool names/descriptions and test against a backed-up, non-production TIA project.
- Approval is required for tools classified as write or unclassified. Reject any action whose tool name or arguments are unexpected.
- Never use this assistant for safety functions, emergency stops, interlocks, or unattended machine control.

## Legacy scaffold

The original Python prototype files are retained temporarily for reference only. They are not required to build or run the .NET application. The active project is `src/TiaAiAssistant.Web`.
