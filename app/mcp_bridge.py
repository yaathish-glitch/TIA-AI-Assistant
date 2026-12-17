import os, shlex
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

class McpBridge:
    def __init__(self):
        self.stack = AsyncExitStack()
        self.session = None
    async def connect(self, project_path: str, dotnet: str, extra_args: str = ""):
        if self.session:
            await self.disconnect()
        if not project_path:
            raise ValueError("Set TIA_MCP_PROJECT in .env")
        if not os.path.isfile(project_path):
            raise FileNotFoundError(f"MCP project file not found: {project_path}")
        args = ["run", "--project", project_path, "--"]
        if extra_args.strip():
            args.extend(shlex.split(extra_args, posix=False))
        params = StdioServerParameters(command=dotnet, args=args, env=os.environ.copy())
        read, write = await self.stack.enter_async_context(stdio_client(params))
        self.session = await self.stack.enter_async_context(ClientSession(read, write))
        await self.session.initialize()
        return await self.list_tools()
    async def list_tools(self):
        if not self.session:
            return []
        result = await self.session.list_tools()
        return [{"name": t.name, "description": t.description or "", "inputSchema": t.inputSchema} for t in result.tools]
    async def call_tool(self, name: str, arguments: dict):
        if not self.session:
            raise RuntimeError("MCP server is not connected.")
        return await self.session.call_tool(name, arguments)
    async def disconnect(self):
        await self.stack.aclose()
        self.stack = AsyncExitStack()
        self.session = None

bridge = McpBridge()
