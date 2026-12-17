---
name: mcp-builder
description: >-
  Expert guide for designing, building, testing, and deploying Model Context Protocol (MCP)
  servers and clients in TypeScript/Node.js and Python. Implements tools, resources,
  prompts, standard schemas (JSON Schema / Zod / Pydantic), error handling, streaming,
  stdio and Streamable HTTP transports, authentication, and security isolation. Use when creating new MCP
  servers, connecting external APIs/databases to AI agents, or debugging MCP tool integrations.
---

# MCP Builder Skill

A complete engineering guide for building production-ready Model Context Protocol (MCP) servers and tool ecosystems.

---

## 1. Core MCP Primitives

1. **Tools**: Executable functions that agents can invoke with arguments to perform actions or side-effects.
2. **Resources**: URI-addressable data (files, database tables, logs, documentation) that can be read or subscribed to by clients.
3. **Prompts**: Reusable prompt templates and workflows exposed to users/agents.

**Transports (spec 2026-07-28):** the standard transports are **stdio** (newline-delimited JSON-RPC over a client-launched subprocess) and **Streamable HTTP** (one MCP endpoint; each message is an HTTP POST, replies come back as JSON or a request-scoped SSE stream). The old standalone HTTP+SSE transport was replaced by Streamable HTTP in spec 2025-03-26 and is legacy; do not build new servers on it. Spec: https://modelcontextprotocol.io/specification/latest

---

## 2. Server Implementation Patterns

### A. TypeScript / JavaScript (Official MCP TypeScript SDK)

> **Version note:** the example below uses the v1 package `@modelcontextprotocol/sdk` (1.x, still published). The v2 SDK splits into `@modelcontextprotocol/server` and `@modelcontextprotocol/client` (stdio transport at `@modelcontextprotocol/server/stdio`, Node HTTP adapter in `@modelcontextprotocol/node`). In v2, prefer `McpServer.registerTool(name, { description, inputSchema: z.object({...}) }, handler)` with Zod v4 (Zod v3 is unsupported); low-level handlers use method strings (`server.setRequestHandler('tools/list', ...)`, `'tools/call'`) instead of `ListToolsRequestSchema`/`CallToolRequestSchema`, and `SSEServerTransport` is removed. Migration guide: https://ts.sdk.modelcontextprotocol.io/v2/migration/upgrade-to-v2

```typescript
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import { z } from "zod";

const server = new Server(
  { name: "custom-service-mcp", version: "1.0.0" },
  { capabilities: { tools: {}, resources: {} } }
);

// 1. Register Available Tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "query_database",
        description: "Executes a parameterized read-only query against the analytics database.",
        inputSchema: {
          type: "object",
          properties: {
            sql: { type: "string", description: "The SQL query string" },
            limit: { type: "number", description: "Maximum rows to return" },
          },
          required: ["sql"],
        },
      },
    ],
  };
});

// 2. Handle Tool Invocations
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  if (name === "query_database") {
    try {
      const result = await executeQuery(args?.sql, args?.limit);
      return {
        content: [{ type: "text", text: JSON.stringify(result, null, 2) }],
      };
    } catch (error: any) {
      return {
        isError: true,
        content: [{ type: "text", text: `Query execution error: ${error.message}` }],
      };
    }
  }
  throw new Error(`Tool not found: ${name}`);
});

// 3. Connect Transport
const transport = new StdioServerTransport();
await server.connect(transport);
```

### B. Python (official `mcp` SDK, `MCPServer`)

> **Version note:** `mcp` 2.x renamed `FastMCP` to `MCPServer`; the v1 import `from mcp.server.fastmcp import FastMCP` now raises `ModuleNotFoundError`. Pin `mcp<2` to keep v1 code running. `run()` accepts `"stdio"` or `"streamable-http"` (prefer these over `"sse"`). Migration guide: https://py.sdk.modelcontextprotocol.io/v2/migration/

```python
from mcp.server.mcpserver import MCPServer
from pydantic import BaseModel, Field

mcp = MCPServer("Custom Python MCP Server")

class SearchQuery(BaseModel):
    query: str = Field(description="Search keyword or regex pattern")
    max_results: int = Field(default=10, description="Max count of items to return")

@mcp.tool()
async def search_records(query: str, max_results: int = 10) -> str:
    """Search records across local knowledge base."""
    # Execute tool logic
    results = perform_search(query, max_results)
    return str(results)

@mcp.resource("config://app-settings")
async def get_app_settings() -> str:
    """Fetch current application configuration."""
    return read_config_file()

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

---

## 3. Best Practices for MCP Tool Design

1. **Tool Granularity & Descriptions**:
   - Write clear, unambiguous tool descriptions. Explain *what* the tool does, *what inputs* are required, and *what outputs* to expect.
   - Design atomic tools rather than mega-tools that do 10 different unrelated things.
2. **Robust Input Validation**:
   - Validate all arguments using JSON Schema, Zod, or Pydantic before executing business logic.
3. **Structured Error Handling**:
   - Set `isError: true` in tool responses when an operation fails rather than crashing the transport process.
   - Return descriptive error messages that guide the agent on how to correct the parameters.
4. **Security & Sandboxing**:
   - Prevent command injection, path traversal (`../`), and arbitrary code execution.
   - Sanitize all external inputs.
   - Never log sensitive credentials (API keys, tokens) to stderr/stdout.
   - With the stdio transport, stdout carries protocol messages only: send all logs to stderr, or the client will fail to parse the stream.
