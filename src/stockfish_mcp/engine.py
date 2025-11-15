"""Stockfish chess engine wrapper for MCP server."""

import subprocess
import logging
import os
import hashlib
from pathlib import Path
from typing import List, Optional, Dict, Any
from functools import lru_cache

logger = logging.getLogger(__name__)


class StockfishError(Exception):
    """Exception raised for Stockfish engine errors."""
    pass


class StockfishEngine:
    """Wrapper for Stockfish chess engine using UCI protocol."""

    def __init__(self, stockfish_path: Optional[str] = None, enable_cache: bool = True, cache_size: int = 128):
        """Initialize the Stockfish engine.
        
        Args:
            stockfish_path: Path to Stockfish binary. If None, checks environment variable or searches common locations.
            enable_cache: Enable position evaluation caching for better performance.
            cache_size: Maximum number of positions to cache (default: 128).
        """
        self.process = None
        self.enable_cache = enable_cache
        self.cache_size = cache_size
        self._position_cache: Dict[str, Any] = {}
        
        # Check environment variable if no path provided
        if not stockfish_path:
            stockfish_path = os.getenv('STOCKFISH_PATH')
        self.stockfish_path = self._find_stockfish(stockfish_path)
        self._start_engine()
        self._configure_engine()
    
    def _configure_engine(self):
        """Configure engine for optimal performance."""
        try:
            # Set hash table size (MB) - improves performance
            self._send_command("setoption name Hash value 128")
            
            # Set number of threads (use 2 for good balance)
            self._send_command("setoption name Threads value 2")
            
            # Wait for engine to be ready after configuration
            self._send_command("isready")
            self._read_until("readyok", timeout=5)
            
            logger.info("Engine configured for optimal performance")
        except Exception as e:
            logger.warning(f"Could not configure engine optimally: {e}")
    
    def _get_cache_key(self, fen: str, depth: int, operation: str = "eval") -> str:
        """Generate cache key for a position.
        
        Args:
            fen: FEN string.
            depth: Search depth.
            operation: Type of operation (eval, best_move, etc).
            
        Returns:
            Cache key string.
        """
        key_string = f"{operation}:{fen}:{depth}"
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _get_from_cache(self, cache_key: str) -> Optional[Any]:
        """Get result from cache if available."""
        if not self.enable_cache:
            return None
        return self._position_cache.get(cache_key)
    
    def _store_in_cache(self, cache_key: str, result: Any):
        """Store result in cache with size limit."""
        if not self.enable_cache:
            return
        
        # Simple LRU: remove oldest if cache is full
        if len(self._position_cache) >= self.cache_size:
            # Remove first item (oldest)
            first_key = next(iter(self._position_cache))
            del self._position_cache[first_key]
        
        self._position_cache[cache_key] = result
    
    def clear_cache(self):
        """Clear the position cache."""
        self._position_cache.clear()
        logger.info("Position cache cleared")

    def _find_stockfish(self, stockfish_path: Optional[str]) -> Path:
        """Find Stockfish binary.
        
        Args:
            stockfish_path: Optional path to Stockfish binary.
            
        Returns:
            Path to Stockfish binary.
            
        Raises:
            StockfishError: If Stockfish binary cannot be found.
        """
        if stockfish_path:
            path = Path(stockfish_path)
            if path.exists() and path.is_file():
                logger.info(f"Using Stockfish from: {path}")
                return path
            else:
                logger.warning(f"Provided path not found: {stockfish_path}")

        # Check common system locations
        import platform
        system = platform.system().lower()
        
        common_paths = [
            Path("/usr/games/stockfish"),
            Path("/usr/bin/stockfish"),
            Path("/usr/local/bin/stockfish"),
            Path("C:/Program Files/Stockfish/stockfish.exe"),
            Path("C:/Program Files (x86)/Stockfish/stockfish.exe"),
        ]
        
        # Try common paths first
        for path in common_paths:
            try:
                if path.exists() and path.is_file():
                    logger.info(f"Found Stockfish at: {path}")
                    return path
            except Exception:
                continue
        
        # Try system PATH with both 'stockfish' and 'stockfish.exe'
        for cmd in ["stockfish", "stockfish.exe"]:
            try:
                result = subprocess.run(
                    [cmd],
                    capture_output=True,
                    timeout=1,
                    text=True,
                    input="quit\n"
                )
                if result.returncode == 0 or "Stockfish" in result.stdout:
                    logger.info(f"Using Stockfish from system PATH: {cmd}")
                    return Path(cmd)
            except FileNotFoundError:
                continue
            except Exception as e:
                logger.debug(f"Error testing {cmd}: {e}")
                continue

        # Provide OS-specific installation instructions
        if system == "windows":
            install_msg = (
                "Stockfish binary not found. Please:\n"
                "1. Download from https://stockfishchess.org/download/windows/\n"
                "2. Extract and place stockfish.exe in C:/Program Files/Stockfish/\n"
                "3. Or add stockfish.exe to your system PATH"
            )
        elif system == "darwin":
            install_msg = "Install: brew install stockfish"
        else:
            install_msg = "Install: sudo apt install stockfish"
        
        raise StockfishError(
            f"Stockfish binary not found. {install_msg}"
        )

    def _start_engine(self):
        """Start the Stockfish engine process."""
        try:
            self.process = subprocess.Popen(
                [str(self.stockfish_path)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            
            # Initialize UCI mode
            self._send_command("uci")
            response = self._read_until("uciok", timeout=5)
            if not any("uciok" in line for line in response):
                raise StockfishError("Failed to initialize UCI mode")
            
            # Set engine ready
            self._send_command("isready")
            response = self._read_until("readyok", timeout=5)
            if not any("readyok" in line for line in response):
                raise StockfishError("Engine not ready")
            
            logger.info("Stockfish engine initialized successfully")
            
        except Exception as e:
            self.stop()
            raise StockfishError(f"Failed to start engine: {e}")

    def _send_command(self, command: str):
        """Send command to engine.
        
        Args:
            command: UCI command to send.
        """
        if not self.process or self.process.poll() is not None:
            raise StockfishError("Engine process not running")
        
        logger.debug(f"Sending: {command}")
        self.process.stdin.write(f"{command}\n")
        self.process.stdin.flush()

    def _read_until(self, keyword: str, timeout: int = 30) -> List[str]:
        """Read output until keyword is found.
        
        Args:
            keyword: Keyword to look for in output.
            timeout: Maximum seconds to wait.
            
        Returns:
            List of output lines.
        """
        import time
        
        if not self.process or self.process.poll() is not None:
            raise StockfishError("Engine process not running")
        
        lines = []
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if self.process.poll() is not None:
                raise StockfishError("Engine process terminated")
            
            line = self.process.stdout.readline().strip()
            if line:
                logger.debug(f"Received: {line}")
                lines.append(line)
                if keyword in line:
                    return lines
        
        raise StockfishError(f"Timeout waiting for '{keyword}'")

    def get_best_move(self, fen: str, depth: int = 15) -> str:
        """Get best move for a position with caching.
        
        Args:
            fen: FEN string representing the position.
            depth: Search depth (default: 15).
            
        Returns:
            Best move in UCI format (e.g., "e2e4").
        """
        # Check cache first
        cache_key = self._get_cache_key(fen, depth, "best_move")
        cached_result = self._get_from_cache(cache_key)
        if cached_result is not None:
            logger.debug(f"Cache hit for best move at depth {depth}")
            return cached_result
        
        try:
            # Set position
            self._send_command(f"position fen {fen}")
            
            # Calculate best move
            self._send_command(f"go depth {depth}")
            response = self._read_until("bestmove", timeout=30)
            
            # Parse best move
            for line in response:
                if line.startswith("bestmove"):
                    parts = line.split()
                    if len(parts) >= 2:
                        best_move = parts[1]
                        logger.info(f"Best move: {best_move}")
                        
                        # Store in cache
                        self._store_in_cache(cache_key, best_move)
                        
                        return best_move
            
            raise StockfishError("No best move in response")
            
        except Exception as e:
            raise StockfishError(f"Error getting best move: {e}")

    def evaluate_position(self, fen: str, depth: int = 15) -> dict:
        """Evaluate a chess position and return detailed analysis with caching.
        
        Args:
            fen: FEN string representing the position.
            depth: Search depth (default: 15).
            
        Returns:
            Dictionary containing evaluation score, best move, and analysis.
        """
        # Check cache first
        cache_key = self._get_cache_key(fen, depth, "evaluate")
        cached_result = self._get_from_cache(cache_key)
        if cached_result is not None:
            logger.debug(f"Cache hit for evaluation at depth {depth}")
            return cached_result
        
        try:
            # Set position
            self._send_command(f"position fen {fen}")
            
            # Calculate evaluation
            self._send_command(f"go depth {depth}")
            response = self._read_until("bestmove", timeout=30)
            
            # Parse response for score and best move
            score_cp = None
            score_mate = None
            best_move = None
            pv_line = []
            final_depth = 0
            
            for line in response:
                if "info" in line and "depth" in line:
                    parts = line.split()
                    
                    # Extract depth
                    if "depth" in parts:
                        try:
                            depth_idx = parts.index("depth")
                            if depth_idx + 1 < len(parts):
                                final_depth = int(parts[depth_idx + 1])
                        except (ValueError, IndexError):
                            pass
                    
                    # Extract centipawn score
                    if "score cp" in line:
                        try:
                            cp_idx = parts.index("cp")
                            if cp_idx + 1 < len(parts):
                                score_cp = int(parts[cp_idx + 1])
                        except (ValueError, IndexError):
                            pass
                    
                    # Extract mate score
                    elif "score mate" in line:
                        try:
                            mate_idx = parts.index("mate")
                            if mate_idx + 1 < len(parts):
                                score_mate = int(parts[mate_idx + 1])
                        except (ValueError, IndexError):
                            pass
                    
                    # Extract principal variation (best line)
                    if "pv" in parts:
                        try:
                            pv_idx = parts.index("pv")
                            pv_line = parts[pv_idx + 1:pv_idx + 6]  # Get first 5 moves
                        except (ValueError, IndexError):
                            pass
                
                elif line.startswith("bestmove"):
                    parts = line.split()
                    if len(parts) >= 2:
                        best_move = parts[1]
            
            if best_move is None:
                raise StockfishError("No best move in response")
            
            # Format evaluation result
            result = {
                "best_move": best_move,
                "depth": final_depth,
                "pv": pv_line
            }
            
            # Add score information
            if score_mate is not None:
                result["evaluation"] = f"Mate in {abs(score_mate)}"
                result["score_type"] = "mate"
                result["score_value"] = score_mate
            elif score_cp is not None:
                # Convert centipawns to pawns
                score_pawns = score_cp / 100.0
                result["evaluation"] = f"{score_pawns:+.2f}"
                result["score_type"] = "cp"
                result["score_value"] = score_cp
            else:
                result["evaluation"] = "Unknown"
                result["score_type"] = "unknown"
                result["score_value"] = None
            
            logger.info(f"Position evaluated: {result['evaluation']}, best move: {best_move}")
            
            # Store in cache
            self._store_in_cache(cache_key, result)
            
            return result
            
        except Exception as e:
            raise StockfishError(f"Error evaluating position: {e}")

    def get_multiple_lines(self, fen: str, depth: int = 15, num_lines: int = 3) -> list:
        """Get multiple best lines for a position.
        
        Args:
            fen: FEN string representing the position.
            depth: Search depth (default: 15).
            num_lines: Number of alternative lines to return (default: 3).
            
        Returns:
            List of dictionaries containing move and evaluation for each line.
        """
        try:
            # Set MultiPV option for multiple lines
            self._send_command(f"setoption name MultiPV value {num_lines}")
            
            # Set position
            self._send_command(f"position fen {fen}")
            
            # Calculate best moves
            self._send_command(f"go depth {depth}")
            response = self._read_until("bestmove", timeout=30)
            
            lines = []
            current_line = {}
            
            for line in response:
                if "info" in line and "multipv" in line:
                    parts = line.split()
                    
                    # Get which line this is
                    multipv_idx = parts.index("multipv")
                    line_num = int(parts[multipv_idx + 1])
                    
                    # Start new line entry
                    if line_num not in [l.get("line_number") for l in lines]:
                        current_line = {"line_number": line_num}
                        lines.append(current_line)
                    else:
                        current_line = next(l for l in lines if l.get("line_number") == line_num)
                    
                    # Extract score
                    if "score cp" in line:
                        cp_idx = parts.index("cp")
                        score_cp = int(parts[cp_idx + 1])
                        current_line["evaluation"] = f"{score_cp / 100.0:+.2f}"
                        current_line["score_cp"] = score_cp
                    elif "score mate" in line:
                        mate_idx = parts.index("mate")
                        score_mate = int(parts[mate_idx + 1])
                        current_line["evaluation"] = f"Mate in {abs(score_mate)}"
                        current_line["score_mate"] = score_mate
                    
                    # Extract principal variation
                    if "pv" in parts:
                        pv_idx = parts.index("pv")
                        current_line["moves"] = parts[pv_idx + 1:pv_idx + 6]
                        current_line["best_move"] = parts[pv_idx + 1] if len(parts) > pv_idx + 1 else None
            
            # Reset MultiPV to 1
            self._send_command("setoption name MultiPV value 1")
            
            # Sort by line number
            lines.sort(key=lambda x: x.get("line_number", 0))
            
            logger.info(f"Found {len(lines)} alternative lines")
            return lines
            
        except Exception as e:
            # Reset MultiPV on error
            try:
                self._send_command("setoption name MultiPV value 1")
            except:
                pass
            raise StockfishError(f"Error getting multiple lines: {e}")

    def stop(self):
        """Stop the engine process."""
        if self.process:
            try:
                logger.info("Stopping Stockfish engine")
                self._send_command("quit")
                self.process.wait(timeout=3)
            except Exception as e:
                logger.warning(f"Error during graceful shutdown: {e}")
                self.process.kill()
            finally:
                self.process = None
                logger.info("Engine stopped")

    def __del__(self):
        """Cleanup when object is destroyed."""
        self.stop()