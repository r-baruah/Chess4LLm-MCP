# Quick Start Guide

## Prerequisites Check

Before starting, ensure you have:

1. **Python 3.10+**
   ```bash
   python --version
   # Should show Python 3.10 or higher
   ```

2. **Poetry** (dependency manager)
   ```bash
   poetry --version
   # If not installed: pip install poetry
   ```

3. **Stockfish** (chess engine)
   ```bash
   stockfish
   # Should start Stockfish engine
   # If not installed:
   # - macOS: brew install stockfish
   # - Linux: sudo apt install stockfish
   # - Windows: Download from https://stockfishchess.org/download/
   ```

## Installation Steps

### 1. Navigate to Project Directory

```bash
cd stockfish-mcp-server
```

### 2. Install Dependencies

```bash
poetry install
```

This will:
- Create a virtual environment
- Install all required packages (mcp, python-chess)
- Set up the project

### 3. Verify Installation

```bash
poetry run python -c "import stockfish_mcp; print('Installation successful!')"
```

## Running the Server

### Test Run (Manual)

```bash
poetry run stockfish-mcp
```

The server will start and wait for MCP commands on stdin. You should see:
```
INFO:stockfish_mcp.engine:Using Stockfish from: /usr/local/bin/stockfish
INFO:stockfish_mcp.engine:Stockfish engine initialized successfully
INFO:stockfish_mcp.server:MCP server running on stdio
```

Press `Ctrl+C` to stop.

### Using with MCP Inspector (Recommended for Testing)

The MCP Inspector provides a web UI to test your server:

```bash
# Install globally (one time)
npm install -g @modelcontextprotocol/inspector

# Run inspector with your server
npx @modelcontextprotocol/inspector poetry run stockfish-mcp
```

Open the URL shown (usually http://localhost:5173) to test your tools interactively.

## Testing the Tools

### Example 1: Get Best Move

**Input:**
```json
{
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
}
```

**Expected Output:**
```
Best move: e2e4
```

### Example 2: Validate Move

**Input:**
```json
{
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
  "move": "e2e4"
}
```

**Expected Output:**
```
Move e2e4 is legal in the given position
```

### Example 3: Get Legal Moves

**Input:**
```json
{
  "fen": "8/8/8/8/8/3k4/8/3K4 w - - 0 1"
}
```

**Expected Output:**
```
Legal moves (8): d1c1, d1c2, d1d2, d1e1, d1e2, ...
```

## Integration with Claude Desktop

### 1. Find Your Config File

**macOS:**
```bash
~/Library/Application Support/Claude/claude_desktop_config.json
```

**Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

### 2. Add Server Configuration

Edit the config file and add:

```json
{
  "mcpServers": {
    "stockfish": {
      "command": "poetry",
      "args": ["run", "stockfish-mcp"],
      "cwd": "/absolute/path/to/stockfish-mcp-server"
    }
  }
}
```

**Important:** Replace `/absolute/path/to/stockfish-mcp-server` with the actual path.

To get the absolute path:
```bash
# Run this in the project directory
pwd  # On macOS/Linux
cd   # On Windows
```

### 3. Restart Claude Desktop

Close and reopen Claude Desktop to load the new configuration.

### 4. Test in Claude

Try asking Claude:

```
"Can you use the Stockfish tools to find the best move in the starting position of chess?"
```

Claude should use the `get_best_move` tool automatically.

## Troubleshooting

### Issue: "Stockfish binary not found"

**Solution:**
1. Install Stockfish (see prerequisites)
2. Or specify path in [`engine.py`](src/stockfish_mcp/engine.py):
   ```python
   engine = StockfishEngine(stockfish_path="/path/to/stockfish")
   ```

### Issue: "Poetry not found"

**Solution:**
```bash
pip install poetry
# Or: curl -sSL https://install.python-poetry.org | python3 -
```

### Issue: "Module not found" errors

**Solution:**
```bash
poetry install --no-root
poetry install
```

### Issue: Claude Desktop not detecting server

**Solution:**
1. Verify config file path is correct
2. Check JSON syntax is valid
3. Ensure absolute path (not relative) is used for `cwd`
4. Check Claude Desktop logs:
   - macOS: `~/Library/Logs/Claude/`
   - Windows: `%APPDATA%\Claude\logs\`

### Issue: Server starts but tools don't work

**Solution:**
1. Check Stockfish is installed and in PATH
2. Test Stockfish directly: `stockfish` in terminal
3. Check server logs for error messages
4. Verify FEN format is correct

## Development Mode

### Running with Debug Logging

Edit [`server.py`](src/stockfish_mcp/server.py):

```python
logging.basicConfig(level=logging.DEBUG)  # Change from INFO
```

### Manual Testing with stdin

You can send MCP commands manually:

```bash
poetry run stockfish-mcp
```

Then paste (JSON-RPC format):
```json
{"jsonrpc":"2.0","id":1,"method":"tools/list"}
```

Press Enter twice to send.

## Next Steps

- Read [`README.md`](README.md) for detailed documentation
- Study [`ARCHITECTURE.md`](ARCHITECTURE.md) to understand how it works
- Modify tools in [`server.py`](src/stockfish_mcp/server.py) to add features
- Check reference implementation at `../chesspal-mcp-engine` for advanced features

## Common FEN Positions for Testing

Starting position:
```
rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
```

After 1.e4:
```
rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1
```

Endgame (King vs King):
```
8/8/8/8/8/3k4/8/3K4 w - - 0 1
```

Checkmate in 1 (white to move):
```
r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 0 1
```

## Resources

- [MCP Documentation](https://modelcontextprotocol.io/)
- [Stockfish Download](https://stockfishchess.org/download/)
- [Python Chess Library](https://python-chess.readthedocs.io/)
- [UCI Protocol](https://www.chessprogramming.org/UCI)