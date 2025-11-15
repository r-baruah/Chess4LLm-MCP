# Windows Setup Guide for Stockfish MCP Server

## Quick Fix: Download Stockfish for Windows

Since you're on Windows, you need to download the Stockfish binary:

### Option 1: Download and Install (Recommended)

1. **Download Stockfish:**
   - Go to: https://stockfishchess.org/download/windows/
   - Download the latest version (e.g., `stockfish-windows-x86-64-avx2.zip`)

2. **Extract the ZIP file:**
   - Right-click the downloaded file → "Extract All..."
   - Extract to a location like `C:\Stockfish\`

3. **Find the executable:**
   - Look for `stockfish.exe` or `stockfish-windows-x86-64-avx2.exe` in the extracted folder
   - Note the full path (e.g., `C:\Stockfish\stockfish-windows-x86-64-avx2.exe`)

4. **Option A - Add to PATH (Easier for future use):**
   ```powershell
   # Open PowerShell as Administrator and run:
   $env:Path += ";C:\Stockfish"
   # Or permanently add C:\Stockfish to system PATH via:
   # System Properties → Environment Variables → Path → Edit → New
   ```

5. **Option B - Update engine.py with direct path:**
   
   Edit [`src/stockfish_mcp/engine.py`](src/stockfish_mcp/engine.py) line 26:
   
   ```python
   # Change from:
   self.stockfish_path = self._find_stockfish(stockfish_path)
   
   # To:
   self.stockfish_path = self._find_stockfish(stockfish_path or r"C:\Stockfish\stockfish-windows-x86-64-avx2.exe")
   ```

### Option 2: Use Scoop Package Manager

If you have Scoop installed:

```powershell
scoop install stockfish
```

### Option 3: Use Chocolatey

If you have Chocolatey installed:

```powershell
choco install stockfish
```

## Verify Installation

After installing, test that Stockfish works:

```powershell
# If added to PATH:
stockfish
# Or with full path:
C:\Stockfish\stockfish-windows-x86-64-avx2.exe
```

You should see:
```
Stockfish 16 by the Stockfish developers (see AUTHORS file)
```

Type `quit` to exit.

## Now Run the MCP Server

Once Stockfish is installed:

```powershell
cd C:\Users\Ripuranjan Baruah\Desktop\mcp\stockfish-mcp-server
poetry run stockfish-mcp
```

You should see:
```
INFO:stockfish_mcp.engine:Found Stockfish at: C:\Stockfish\stockfish.exe
INFO:stockfish_mcp.engine:Stockfish engine initialized successfully
INFO:stockfish_mcp.server:MCP server running on stdio
```

## Alternative: Use Environment Variable

Set an environment variable pointing to your Stockfish:

```powershell
# Temporary (current session only):
$env:STOCKFISH_PATH = "C:\Stockfish\stockfish-windows-x86-64-avx2.exe"

# Then run:
poetry run stockfish-mcp
```

To make it permanent:
1. Search Windows for "Environment Variables"
2. Click "Edit the system environment variables"
3. Click "Environment Variables..." button
4. Under "User variables", click "New..."
5. Variable name: `STOCKFISH_PATH`
6. Variable value: `C:\Stockfish\stockfish-windows-x86-64-avx2.exe`
7. Click OK on all dialogs
8. Restart PowerShell/Terminal

## Troubleshooting

### Error: "Stockfish binary not found"

**Solution:** Make sure you've downloaded Stockfish and either:
- Added it to PATH, OR
- Set STOCKFISH_PATH environment variable, OR
- Modified engine.py with the direct path

### Error: "Permission denied"

**Solution:** Make sure the stockfish.exe file is executable:
- Right-click → Properties → Unblock (if there's a security warning)

### Error: "The system cannot find the file specified"

**Solution:** Double-check the path to stockfish.exe is correct. Use absolute paths like:
```
C:\Stockfish\stockfish-windows-x86-64-avx2.exe
```

## Quick Test Commands

Once working, test the server:

```powershell
# In PowerShell, navigate to project:
cd "C:\Users\Ripuranjan Baruah\Desktop\mcp\stockfish-mcp-server"

# Run server:
poetry run stockfish-mcp

# You should see initialization messages
# Press Ctrl+C to stop
```

## Next Steps

After Stockfish is working:
1. Copy the config to Claude Desktop (see [`claude_desktop_config.json`](claude_desktop_config.json))
2. Restart Claude Desktop
3. Ask Claude to use the Stockfish tools

## Downloads

- **Stockfish Official:** https://stockfishchess.org/download/
- **Stockfish GitHub:** https://github.com/official-stockfish/Stockfish/releases