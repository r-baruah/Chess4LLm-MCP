"""MCP Server implementation for Stockfish chess engine."""

import asyncio
import logging
from typing import Any, Optional
from dotenv import load_dotenv

from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    CallToolResult,
    EmptyResult,
)
import chess

from .engine import StockfishEngine, StockfishError

# Load environment variables from .env file
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global engine instance
engine: Optional[StockfishEngine] = None


def create_server() -> Server:
    """Create and configure the MCP server."""
    server = Server("stockfish-mcp-server")
    
    @server.list_tools()
    async def handle_list_tools() -> list[Tool]:
        """List available tools."""
        return [
            Tool(
                name="get_best_move",
                description="Calculate the best move for a chess position using Stockfish engine",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "fen": {
                            "type": "string",
                            "description": "Board position in FEN (Forsyth-Edwards Notation) format",
                        },
                        "depth": {
                            "type": "integer",
                            "description": "Search depth (1-20, default: 15)",
                            "default": 15,
                            "minimum": 1,
                            "maximum": 20,
                        },
                    },
                    "required": ["fen"],
                },
            ),
            Tool(
                name="validate_move",
                description="Validate if a move is legal in a given chess position",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "fen": {
                            "type": "string",
                            "description": "Board position in FEN format",
                        },
                        "move": {
                            "type": "string",
                            "description": "Move in UCI format (e.g., 'e2e4', 'e7e8q' for promotion)",
                        },
                    },
                    "required": ["fen", "move"],
                },
            ),
            Tool(
                name="get_legal_moves",
                description="Get all legal moves for a chess position",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "fen": {
                            "type": "string",
                            "description": "Board position in FEN format",
                        },
                    },
                    "required": ["fen"],
                },
            ),
            Tool(
                name="evaluate_position",
                description="Get a detailed evaluation of the chess position including score, best move, and principal variation",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "fen": {
                            "type": "string",
                            "description": "Board position in FEN format",
                        },
                        "depth": {
                            "type": "integer",
                            "description": "Search depth (1-20, default: 15)",
                            "default": 15,
                            "minimum": 1,
                            "maximum": 20,
                        },
                    },
                    "required": ["fen"],
                },
            ),
            Tool(
                name="get_multiple_lines",
                description="Get multiple best move alternatives with evaluations (up to 5 variations)",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "fen": {
                            "type": "string",
                            "description": "Board position in FEN format",
                        },
                        "depth": {
                            "type": "integer",
                            "description": "Search depth (1-20, default: 15)",
                            "default": 15,
                            "minimum": 1,
                            "maximum": 20,
                        },
                        "num_lines": {
                            "type": "integer",
                            "description": "Number of alternative lines to analyze (1-5, default: 3)",
                            "default": 3,
                            "minimum": 1,
                            "maximum": 5,
                        },
                    },
                    "required": ["fen"],
                },
            ),
            Tool(
                name="clear_cache",
                description="Clear the engine's position cache to free memory (useful after analyzing many positions)",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
        ]

    @server.call_tool()
    async def handle_call_tool(
        name: str, arguments: dict[str, Any] | None
    ) -> list[TextContent]:
        """Handle tool execution requests."""
        global engine
        
        try:
            if name == "get_best_move":
                if not engine:
                    raise StockfishError("Engine not initialized")
                
                fen = arguments.get("fen")
                depth = arguments.get("depth", 15)
                
                if not fen:
                    raise ValueError("FEN position is required")
                
                # Validate FEN
                try:
                    chess.Board(fen)
                except ValueError as e:
                    raise ValueError(f"Invalid FEN: {e}")
                
                # Get best move
                best_move = engine.get_best_move(fen, depth)
                
                return [
                    TextContent(
                        type="text",
                        text=f"Best move: {best_move}",
                    )
                ]
            
            elif name == "validate_move":
                fen = arguments.get("fen")
                move = arguments.get("move")
                
                if not fen or not move:
                    raise ValueError("FEN and move are required")
                
                # Validate FEN and move
                try:
                    board = chess.Board(fen)
                    move_obj = chess.Move.from_uci(move)
                    is_legal = move_obj in board.legal_moves
                    
                    return [
                        TextContent(
                            type="text",
                            text=f"Move {move} is {'legal' if is_legal else 'illegal'} in the given position",
                        )
                    ]
                except ValueError as e:
                    raise ValueError(f"Invalid FEN or move format: {e}")
            
            elif name == "get_legal_moves":
                fen = arguments.get("fen")
                
                if not fen:
                    raise ValueError("FEN position is required")
                
                try:
                    board = chess.Board(fen)
                    legal_moves = [move.uci() for move in board.legal_moves]
                    
                    # Categorize moves for better readability
                    captures = []
                    checks = []
                    normal_moves = []
                    
                    for move in board.legal_moves:
                        move_uci = move.uci()
                        board.push(move)
                        
                        if board.is_check():
                            checks.append(move_uci)
                        elif board.is_capture(move):
                            captures.append(move_uci)
                        else:
                            normal_moves.append(move_uci)
                        
                        board.pop()
                    
                    # Format response with categories
                    response_parts = [f"♟️ Legal Moves ({len(legal_moves)} total):"]
                    
                    if checks:
                        response_parts.append(f"   ✓ Checks ({len(checks)}): {', '.join(checks)}")
                    if captures:
                        response_parts.append(f"   ✗ Captures ({len(captures)}): {', '.join(captures)}")
                    if normal_moves:
                        response_parts.append(f"   • Regular ({len(normal_moves)}): {', '.join(normal_moves[:20])}")
                        if len(normal_moves) > 20:
                            response_parts.append(f"     ... and {len(normal_moves) - 20} more")
                    
                    return [
                        TextContent(
                            type="text",
                            text="\n".join(response_parts),
                        )
                    ]
                except ValueError as e:
                    raise ValueError(f"Invalid FEN: {e}")
            
            elif name == "evaluate_position":
                if not engine:
                    raise StockfishError("Engine not initialized")
                
                fen = arguments.get("fen")
                depth = arguments.get("depth", 15)
                
                if not fen:
                    raise ValueError("FEN position is required")
                
                try:
                    board = chess.Board(fen)
                except ValueError as e:
                    raise ValueError(f"Invalid FEN: {e}")
                
                # Get detailed evaluation
                result = engine.evaluate_position(fen, depth)
                
                # Format response
                response_parts = [
                    f"📊 Position Evaluation (depth {result['depth']}):",
                    f"   Score: {result['evaluation']}",
                    f"   Best move: {result['best_move']}"
                ]
                
                if result.get('pv') and len(result['pv']) > 0:
                    pv_str = ' '.join(result['pv'])
                    response_parts.append(f"   Principal variation: {pv_str}")
                
                return [
                    TextContent(
                        type="text",
                        text="\n".join(response_parts),
                    )
                ]
            
            elif name == "get_multiple_lines":
                if not engine:
                    raise StockfishError("Engine not initialized")
                
                fen = arguments.get("fen")
                depth = arguments.get("depth", 15)
                num_lines = arguments.get("num_lines", 3)
                
                if not fen:
                    raise ValueError("FEN position is required")
                
                try:
                    board = chess.Board(fen)
                except ValueError as e:
                    raise ValueError(f"Invalid FEN: {e}")
                
                # Get multiple lines
                lines = engine.get_multiple_lines(fen, depth, num_lines)
                
                if not lines:
                    return [
                        TextContent(
                            type="text",
                            text="No alternative lines found",
                        )
                    ]
                
                # Format response
                response_parts = [f"🎯 Top {len(lines)} Move Alternatives:\n"]
                
                for i, line in enumerate(lines, 1):
                    eval_str = line.get('evaluation', 'N/A')
                    best_move = line.get('best_move', 'N/A')
                    moves = line.get('moves', [])
                    
                    line_str = f"{i}. {best_move} ({eval_str})"
                    if len(moves) > 1:
                        continuation = ' '.join(moves[1:4])  # Show next 3 moves
                        line_str += f" → {continuation}"
                    
                    response_parts.append(f"   {line_str}")
                
                return [
                    TextContent(
                        type="text",
                        text="\n".join(response_parts),
                    )
                ]
            
            elif name == "clear_cache":
                if not engine:
                    raise StockfishError("Engine not initialized")
                
                # Clear the cache
                engine.clear_cache()
                
                return [
                    TextContent(
                        type="text",
                        text="✓ Position cache cleared successfully. Memory freed for new analysis.",
                    )
                ]
            
            else:
                raise ValueError(f"Unknown tool: {name}")
        
        except Exception as e:
            logger.error(f"Error executing tool {name}: {e}")
            return [
                TextContent(
                    type="text",
                    text=f"Error: {str(e)}",
                )
            ]

    return server


async def run_server():
    """Run the MCP server."""
    global engine
    
    try:
        # Initialize engine
        logger.info("Initializing Stockfish engine...")
        engine = StockfishEngine()
        logger.info("Stockfish engine ready")
        
        # Create and run server
        server = create_server()
        
        async with stdio_server() as (read_stream, write_stream):
            logger.info("MCP server running on stdio")
            await server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="stockfish-mcp-server",
                    server_version="0.1.0",
                    capabilities=server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={},
                    ),
                ),
            )
    
    except Exception as e:
        logger.error(f"Server error: {e}")
        raise
    
    finally:
        # Cleanup
        if engine:
            logger.info("Shutting down engine...")
            engine.stop()


def main():
    """Main entry point."""
    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    main()