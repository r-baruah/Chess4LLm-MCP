# Architecture Documentation

## Overview

This document explains how the Stockfish MCP Server works and how the Model Context Protocol (MCP) is implemented.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Claude Desktop                        │
│                      (or other MCP Client)                   │
└─────────────────────────┬───────────────────────────────────┘
                          │ stdio (JSON-RPC)
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                    MCP Server (server.py)                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Tool Handlers                              │  │
│  │  • get_best_move                                      │  │
│  │  • validate_move                                      │  │
│  │  • get_legal_moves                                    │  │
│  │  • evaluate_position                                  │  │
│  └────────────────────┬─────────────────────────────────┘  │
│                       │                                      │
│  ┌────────────────────▼─────────────────────────────────┐  │
│  │         Engine Wrapper (engine.py)                    │  │
│  │  • UCI Protocol Handler                               │  │
│  │  • Process Management                                 │  │
│  └────────────────────┬─────────────────────────────────┘  │
└───────────────────────┼─────────────────────────────────────┘
                        │ UCI Protocol
                        │ (subprocess stdin/stdout)
┌───────────────────────▼─────────────────────────────────────┐
│                  Stockfish Engine Binary                     │
│                    (External Process)                        │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. MCP Server Layer ([`server.py`](src/stockfish_mcp/server.py))

**Purpose**: Implements the Model Context Protocol to expose chess functionality as tools.

**Key Components**:

- **Server Instance**: Created using `mcp.server.Server` class
- **Tool Registration**: Uses decorators to register tool handlers
  - `@server.list_tools()`: Returns available tools and their schemas
  - `@server.call_tool()`: Handles tool execution requests
- **Stdio Communication**: Uses `stdio_server()` for JSON-RPC communication

**Tool Schema Example**:
```python
Tool(
    name="get_best_move",
    description="Calculate the best move...",
    inputSchema={
        "type": "object",
        "properties": {
            "fen": {"type": "string", ...},
            "depth": {"type": "integer", ...}
        },
        "required": ["fen"]
    }
)
```

**Request Flow**:
1. Client sends tool call request via stdio
2. Server validates request against tool schema
3. Server executes tool handler
4. Server returns result as `TextContent`

### 2. Engine Wrapper Layer ([`engine.py`](src/stockfish_mcp/engine.py))

**Purpose**: Manages Stockfish engine process and UCI protocol communication.

**Key Features**:

- **Engine Discovery**: Searches for Stockfish in common locations
- **Process Management**: Starts/stops subprocess safely
- **UCI Protocol**: Implements Universal Chess Interface commands
- **Error Handling**: Wraps engine errors with meaningful messages

**UCI Protocol Flow**:
```
Client → Engine
─────────────────
uci              → Initialize engine
isready          → Check if ready
position fen ... → Set board position
go depth 15      → Calculate best move
quit             → Shutdown engine

Engine → Client
─────────────────
uciok            ← Engine initialized
readyok          ← Engine ready
bestmove e2e4    ← Best move found
```

**Implementation Pattern**:
```python
def _send_command(self, command: str):
    """Send command to engine stdin"""
    self.process.stdin.write(f"{command}\n")
    self.process.stdin.flush()

def _read_until(self, keyword: str, timeout: int):
    """Read from stdout until keyword found"""
    while time.time() - start_time < timeout:
        line = self.process.stdout.readline()
        if keyword in line:
            return lines
```

### 3. Integration Layer

**Chess Logic** (`python-chess` library):
- FEN validation and parsing
- Legal move generation
- Move validation
- Position evaluation

**Coordination**:
```python
# Validate FEN with python-chess
board = chess.Board(fen)

# Calculate move with Stockfish
best_move = engine.get_best_move(fen, depth)

# Validate result
move_obj = chess.Move.from_uci(best_move)
```

## Communication Protocols

### MCP Protocol (JSON-RPC)

The MCP protocol uses JSON-RPC 2.0 over stdio for communication.

**Tool Call Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "get_best_move",
    "arguments": {
      "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
      "depth": 15
    }
  }
}
```

**Tool Call Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Best move: e2e4"
      }
    ]
  }
}
```

### UCI Protocol (Text-based)

Stockfish uses the Universal Chess Interface protocol.

**Command Examples**:
```
→ uci
← id name Stockfish 16
← id author T. Romstad, M. Costalba, J. Kiiski, G. Linscott
← uciok

→ position fen rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
→ go depth 15
← info depth 1 score cp 60 ...
← info depth 2 score cp 70 ...
...
← bestmove e2e4 ponder e7e5
```

## Key Design Decisions

### 1. Stdio vs HTTP Transport

**Choice**: Stdio (standard input/output)

**Rationale**:
- Simpler implementation (no server/port management)
- Standard for MCP desktop integrations
- Better security (no network exposure)
- Direct process communication

### 2. Synchronous vs Async Engine Communication

**Choice**: Synchronous with timeouts

**Rationale**:
- Stockfish communication is inherently sequential
- Simpler error handling
- Async wrapper at server level is sufficient
- Timeout prevents hanging

### 3. Tool Response Format

**Choice**: Descriptive text responses

**Rationale**:
- Easy for LLMs to parse and understand
- Human-readable for debugging
- Flexible for different use cases

**Example**:
```python
return [
    TextContent(
        type="text",
        text=f"Best move: {best_move}"
    )
]
```

### 4. Error Handling Strategy

**Layers of error handling**:
1. Input validation (FEN, move format)
2. Engine errors (process, communication)
3. Protocol errors (MCP, UCI)

**Pattern**:
```python
try:
    # Validate input
    board = chess.Board(fen)
    
    # Execute operation
    result = engine.get_best_move(fen)
    
    # Return success
    return [TextContent(type="text", text=f"Result: {result}")]
    
except ValueError as e:
    # Validation error
    return [TextContent(type="text", text=f"Invalid input: {e}")]
    
except StockfishError as e:
    # Engine error
    return [TextContent(type="text", text=f"Engine error: {e}")]
```

## Lifecycle Management

### Server Lifecycle

```python
async def run_server():
    try:
        # 1. Initialize engine
        engine = StockfishEngine()
        
        # 2. Create server
        server = create_server()
        
        # 3. Run server loop
        async with stdio_server() as (read, write):
            await server.run(read, write, options)
    
    finally:
        # 4. Cleanup
        if engine:
            engine.stop()
```

### Engine Lifecycle

```python
class StockfishEngine:
    def __init__(self):
        # 1. Find binary
        self.stockfish_path = self._find_stockfish()
        
        # 2. Start process
        self._start_engine()
        
        # 3. Initialize UCI
        self._send_command("uci")
        self._read_until("uciok")
    
    def stop(self):
        # 4. Graceful shutdown
        self._send_command("quit")
        self.process.wait(timeout=3)
    
    def __del__(self):
        # 5. Cleanup on destruction
        self.stop()
```

## Comparison with Reference Implementation

### Similarities with `chesspal-mcp-engine`

1. **Engine Wrapper Pattern**: Both use subprocess for Stockfish
2. **UCI Protocol**: Same UCI command sequences
3. **Chess Library**: Both use `python-chess`
4. **Error Handling**: Similar exception hierarchy

### Key Differences

| Feature | This Implementation | chesspal-mcp-engine |
|---------|-------------------|---------------------|
| MCP Framework | Raw MCP SDK | FastMCP framework |
| Transport | Stdio only | Stdio + SSE/HTTP |
| Configuration | Hardcoded | Environment variables + settings |
| Health Checks | None | Separate health server |
| Logging | Basic logging | Structured logging (structlog) |
| Testing | Minimal | Comprehensive test suite |
| Complexity | ~200 LOC | ~1000+ LOC |

### Why Simpler?

This implementation focuses on:
- **Learning**: Easier to understand MCP concepts
- **Clarity**: Less abstraction, more direct implementation
- **Essentials**: Only core features, no extras

## Extension Points

### Adding New Tools

1. Define tool schema in `handle_list_tools()`
2. Add handler in `handle_call_tool()`
3. Implement logic using engine wrapper

**Example**:
```python
@server.list_tools()
async def handle_list_tools():
    return [
        # ... existing tools ...
        Tool(
            name="analyze_game",
            description="Analyze a complete game",
            inputSchema={...}
        )
    ]

@server.call_tool()
async def handle_call_tool(name, arguments):
    if name == "analyze_game":
        # Implementation
        pgn = arguments.get("pgn")
        analysis = analyze_game(pgn)
        return [TextContent(type="text", text=analysis)]
```

### Supporting Other Engines

Modify [`engine.py`](src/stockfish_mcp/engine.py) to support multiple engines:

```python
class ChessEngine(ABC):
    @abstractmethod
    def get_best_move(self, fen: str, depth: int) -> str:
        pass

class StockfishEngine(ChessEngine):
    # Current implementation
    pass

class LeelaEngine(ChessEngine):
    # Leela Chess Zero implementation
    pass
```

### Adding HTTP Transport

Create additional server entry point:

```python
from mcp.server.sse import sse_server

async def run_sse_server():
    server = create_server()
    async with sse_server(host="0.0.0.0", port=8000) as streams:
        await server.run(*streams, options)
```

## Resources

- [MCP Protocol Specification](https://spec.modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [UCI Protocol](https://www.chessprogramming.org/UCI)
- [Stockfish Documentation](https://github.com/official-stockfish/Stockfish)