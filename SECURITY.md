# Security Policy

## Supported Versions

We release patches for security vulnerabilities for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 0.2.x   | :white_check_mark: |
| 0.1.x   | :x:                |

## Reporting a Vulnerability

We take the security of Stockfish MCP Server seriously. If you believe you have found a security vulnerability, please report it to us as described below.

### Where to Report

**Please do NOT report security vulnerabilities through public GitHub issues.**

Instead, please report them via one of the following methods:

1. **GitHub Security Advisories** (Preferred)
   - Navigate to the repository's Security tab
   - Click "Report a vulnerability"
   - Fill out the advisory form

2. **Email**
   - Send an email to: [your-email@example.com]
   - Use subject line: `[SECURITY] Brief description`

### What to Include

Please include the following information in your report:

- **Type of vulnerability** (e.g., code injection, privilege escalation)
- **Full paths** of source file(s) related to the vulnerability
- **Location** of the affected source code (tag/branch/commit or direct URL)
- **Step-by-step instructions** to reproduce the issue
- **Proof-of-concept or exploit code** (if possible)
- **Impact** of the vulnerability
- **Suggested fix** (if you have one)

### What to Expect

After submitting a vulnerability report, you can expect:

1. **Acknowledgment**: Within 48 hours
2. **Initial Assessment**: Within 5 business days
3. **Regular Updates**: Every 5-7 days on the status
4. **Resolution Timeline**: Depends on severity
   - Critical: 7 days
   - High: 30 days
   - Medium: 90 days
   - Low: Best effort

### Disclosure Policy

- **Coordinated Disclosure**: We follow coordinated disclosure
- **90-Day Timeline**: We aim to resolve issues within 90 days
- **Public Disclosure**: After fix is released or 90 days (whichever comes first)
- **Credit**: Security researchers will be credited (unless they prefer anonymity)

## Security Considerations

### Known Security Aspects

#### 1. Subprocess Execution
The server executes Stockfish as a subprocess. Considerations:
- ✅ **Input Validation**: All FEN positions are validated before passing to engine
- ✅ **No User Commands**: Users cannot execute arbitrary commands
- ✅ **Controlled Environment**: Engine runs with standard permissions
- ⚠️ **Local Only**: Designed for local stdio communication only

#### 2. Environment Variables
Configuration via `.env` file:
- ✅ **Not in Repository**: `.env` is in `.gitignore`
- ✅ **Example Provided**: `.env.example` shows format without sensitive data
- ⚠️ **User Responsibility**: Users must secure their `.env` file

#### 3. Cache System
Position caching for performance:
- ✅ **Memory Only**: Cache is not persisted to disk
- ✅ **No Sensitive Data**: Only chess positions and evaluations stored
- ✅ **Size Limited**: Cache has configurable size limit (default: 128 positions)
- ✅ **Manual Clear**: Users can clear cache via `clear_cache` tool

#### 4. MCP Communication
Stdio-based protocol:
- ✅ **Local Only**: No network exposure by default
- ✅ **JSON-RPC**: Standard protocol with validation
- ✅ **No Authentication**: Not needed for local stdio
- ⚠️ **Trust Model**: Assumes trusted local MCP client

### Security Best Practices for Users

#### 1. Installation
```bash
# Verify Stockfish binary before use
stockfish --version

# Install dependencies from lock file
poetry install --no-root

# Verify installation
poetry run python -c "import stockfish_mcp; print('OK')"
```

#### 2. Configuration
```bash
# Use .env for configuration (not hardcoded paths)
cp .env.example .env
# Edit .env with secure editor

# Set appropriate file permissions (Unix/Linux)
chmod 600 .env
```

#### 3. Deployment
- **Local Use Only**: Do not expose over network without proper security
- **Trusted Clients**: Only use with trusted MCP clients
- **Regular Updates**: Keep dependencies updated
- **Monitor Logs**: Check logs for suspicious activity

#### 4. Dependencies
```bash
# Audit dependencies regularly
poetry show --outdated

# Update dependencies
poetry update

# Check for known vulnerabilities (requires safety)
poetry run safety check
```

### Potential Security Issues

#### Low Risk

**Input Validation**
- **Issue**: Malformed FEN strings could cause errors
- **Mitigation**: All FEN validated by python-chess library before use
- **Status**: ✅ Handled

**Resource Exhaustion**
- **Issue**: Deep analysis could consume CPU/memory
- **Mitigation**: Depth limited to 1-20, cache size limited
- **Status**: ✅ Handled

#### No Known High/Critical Issues

We are not currently aware of any high or critical security vulnerabilities.

## Security Updates

Security updates will be released as:
- **Patch versions** (0.2.x) for minor security fixes
- **Minor versions** (0.x.0) for significant security improvements
- **Documented** in CHANGELOG.md with [SECURITY] tag

Subscribe to:
- GitHub Security Advisories for this repository
- GitHub Releases for version updates
- Watch repository for security-related issues

## Compliance

This project:
- ✅ Uses MIT License (permissive, no warranty)
- ✅ Includes LICENSE file
- ✅ Documents dependencies in pyproject.toml
- ✅ Provides secure configuration examples
- ✅ Follows OWASP best practices for Python

## Acknowledgments

We thank the following for responsible disclosure:
- (None yet - be the first!)

## Contact

For security inquiries: [your-email@example.com]

For general questions: Use GitHub Issues (non-security only)

---

**Last Updated**: 2025-11-15  
**Version**: 0.2.0