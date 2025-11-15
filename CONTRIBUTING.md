# Contributing to Stockfish MCP Server

First off, thank you for considering contributing to Stockfish MCP Server! It's people like you that make this project better for everyone.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)

---

## Code of Conduct

This project and everyone participating in it is governed by our commitment to fostering an open and welcoming environment. We pledge to make participation in our project a harassment-free experience for everyone.

### Our Standards

**Positive behavior includes:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

**Unacceptable behavior includes:**
- Trolling, insulting/derogatory comments, and personal attacks
- Public or private harassment
- Publishing others' private information without permission
- Other conduct which could reasonably be considered inappropriate

---

## Getting Started

### Prerequisites

- Python 3.10 or higher
- Poetry for dependency management
- Stockfish chess engine
- Git for version control
- Basic understanding of MCP protocol (helpful but not required)

### First-Time Setup

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/Chess4LLm-MCP.git
   cd Chess4LLm-MCP
   ```

3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/r-baruah/Chess4LLm-MCP.git
   ```

4. **Install dependencies**:
   ```bash
   poetry install --with dev
   ```

5. **Install Stockfish** (if not already installed):
   - macOS: `brew install stockfish`
   - Linux: `sudo apt install stockfish`
   - Windows: Download from [stockfishchess.org](https://stockfishchess.org/download/)

---

## Development Setup

### Create Development Environment

```bash
# Create and activate virtual environment
poetry shell

# Install development dependencies
poetry install --with dev

# Verify setup
poetry run pytest
```

### Configure Pre-commit Hooks (Optional)

```bash
# Install pre-commit
pip install pre-commit

# Setup hooks
pre-commit install

# Run against all files
pre-commit run --all-files
```

---

## How to Contribute

### Reporting Bugs

Before creating bug reports, please check existing issues. When creating a bug report, include:

- **Clear descriptive title**
- **Detailed description** of the issue
- **Steps to reproduce** the behavior
- **Expected behavior**
- **Actual behavior**
- **Screenshots** (if applicable)
- **Environment details**:
  - OS and version
  - Python version
  - Stockfish version
  - Poetry version

**Bug Report Template:**
```markdown
## Description
[Clear description of the bug]

## Steps to Reproduce
1. Step one
2. Step two
3. Step three

## Expected Behavior
[What should happen]

## Actual Behavior
[What actually happens]

## Environment
- OS: [e.g., Windows 11, macOS 14, Ubuntu 22.04]
- Python: [e.g., 3.10.5]
- Stockfish: [e.g., 16]
- Poetry: [e.g., 1.7.0]

## Additional Context
[Any other relevant information]
```

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Clear descriptive title**
- **Detailed description** of the enhancement
- **Use cases** explaining why this would be useful
- **Examples** of how it would work
- **Mockups or diagrams** (if applicable)

---

## Coding Standards

### Python Style Guide

We follow **PEP 8** with some modifications:

```python
# Line length: 120 characters max (configured in pyproject.toml)
# Use type hints for all function parameters and return values
# Use docstrings for all public functions, classes, and modules

def calculate_best_move(fen: str, depth: int = 15) -> str:
    """Calculate the best move for a chess position.
    
    Args:
        fen: FEN string representing the position.
        depth: Search depth (default: 15).
        
    Returns:
        Best move in UCI format (e.g., "e2e4").
        
    Raises:
        StockfishError: If engine calculation fails.
    """
    pass
```

### Code Formatting

Use **Black** and **isort** for consistent code formatting:

```bash
# Format code
poetry run black src/ tests/

# Sort imports
poetry run isort src/ tests/

# Check formatting without changes
poetry run black --check src/ tests/
```

### Type Checking

Use type hints throughout:

```python
from typing import List, Optional, Dict, Any

def process_moves(moves: List[str], depth: Optional[int] = None) -> Dict[str, Any]:
    """Process chess moves with optional depth."""
    pass
```

---

## Testing Guidelines

### Writing Tests

- Place tests in the `tests/` directory
- Mirror the structure of `src/` directory
- Use descriptive test names
- Test edge cases and error conditions
- Aim for >80% code coverage

**Example Test:**
```python
import pytest
from stockfish_mcp.engine import StockfishEngine, StockfishError

def test_get_best_move_starting_position():
    """Test best move calculation for starting position."""
    engine = StockfishEngine()
    fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    
    best_move = engine.get_best_move(fen, depth=10)
    
    assert best_move in ["e2e4", "d2d4", "Ng1f3", "c2c4"]
    engine.stop()

def test_get_best_move_invalid_fen():
    """Test error handling for invalid FEN."""
    engine = StockfishEngine()
    
    with pytest.raises(StockfishError):
        engine.get_best_move("invalid fen", depth=10)
    
    engine.stop()
```

### Running Tests

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=stockfish_mcp

# Run specific test file
poetry run pytest tests/test_engine.py

# Run specific test
poetry run pytest tests/test_engine.py::test_get_best_move_starting_position

# Run with verbose output
poetry run pytest -v

# Run and stop at first failure
poetry run pytest -x
```

---

## Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Adding or updating tests
- `chore`: Maintenance tasks
- `ci`: CI/CD changes

**Examples:**
```bash
feat(engine): add multi-line analysis support

- Implement get_multiple_lines() method
- Use Stockfish MultiPV feature
- Add tests for multiple line analysis

Closes #123

fix(server): handle engine timeout errors

Previously, engine timeouts would crash the server. Now they are
caught and returned as user-friendly error messages.

Fixes #456

docs(readme): update installation instructions

Add Windows-specific setup steps and troubleshooting tips.
```

### Commit Best Practices

- Write clear, concise commit messages
- Use present tense ("Add feature" not "Added feature")
- Limit subject line to 72 characters
- Separate subject from body with blank line
- Reference issues and pull requests
- Make atomic commits (one logical change per commit)

---

## Pull Request Process

### Before Submitting

1. **Update your fork**:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Create feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make changes**:
   - Write code following style guidelines
   - Add tests for new functionality
   - Update documentation as needed

4. **Test locally**:
   ```bash
   poetry run pytest
   poetry run black --check src/ tests/
   poetry run isort --check src/ tests/
   ```

5. **Commit changes**:
   ```bash
   git add .
   git commit -m "feat: your feature description"
   ```

### Submitting Pull Request

1. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Open Pull Request** on GitHub with:
   - Clear title describing the change
   - Detailed description of what changed and why
   - Reference to related issues
   - Screenshots/examples (if applicable)

3. **PR Description Template**:
   ```markdown
   ## Description
   [Clear description of changes]

   ## Type of Change
   - [ ] Bug fix (non-breaking change fixing an issue)
   - [ ] New feature (non-breaking change adding functionality)
   - [ ] Breaking change (fix or feature causing existing functionality to change)
   - [ ] Documentation update

   ## How Has This Been Tested?
   [Describe testing approach]

   ## Checklist
   - [ ] Code follows project style guidelines
   - [ ] Self-review completed
   - [ ] Code commented where needed
   - [ ] Documentation updated
   - [ ] No new warnings generated
   - [ ] Tests added/updated
   - [ ] All tests passing
   - [ ] Dependent changes merged

   ## Related Issues
   Closes #[issue number]
   ```

### Review Process

1. **Automated checks** must pass (if configured)
2. **Code review** by maintainers
3. **Requested changes** addressed
4. **Final approval** from maintainer
5. **Merge** by maintainer

---

## Development Workflow

### Typical Development Cycle

```bash
# 1. Sync with upstream
git checkout main
git fetch upstream
git rebase upstream/main
git push origin main

# 2. Create feature branch
git checkout -b feature/new-feature

# 3. Develop and test iteratively
# ... make changes ...
poetry run pytest
poetry run black src/
poetry run isort src/

# 4. Commit changes
git add .
git commit -m "feat: add new feature"

# 5. Push and create PR
git push origin feature/new-feature
# Then create PR on GitHub
```

### Working with Issues

1. **Comment** on the issue you want to work on
2. **Wait for assignment** from maintainers
3. **Reference** the issue in your PR
4. **Update** the issue with progress

---

## Areas for Contribution

### High Priority

- [ ] Persistent cache implementation
- [ ] Time-based analysis support
- [ ] Comprehensive test suite
- [ ] Performance benchmarking
- [ ] Windows compatibility improvements

### Medium Priority

- [ ] Opening book integration
- [ ] Tablebase support
- [ ] PGN import/export
- [ ] Additional engine support (Leela, etc.)
- [ ] HTTP/SSE transport

### Documentation

- [ ] Architecture deep dives
- [ ] Tutorial videos
- [ ] Example use cases
- [ ] API reference
- [ ] Troubleshooting guides

### Always Welcome

- Bug fixes
- Documentation improvements
- Test coverage improvements
- Performance optimizations
- Code refactoring

---

## Questions?

- **Documentation**: Check [README.md](README.md), [ARCHITECTURE.md](ARCHITECTURE.md)
- **Issues**: Search existing [issues](../../issues)
- **Discussions**: Join [discussions](../../discussions)
- **Contact**: Open an issue for questions

---

## Recognition

Contributors will be recognized in:
- README.md acknowledgments
- Release notes
- GitHub contributors page

Thank you for contributing to Stockfish MCP Server! 🎉♟️