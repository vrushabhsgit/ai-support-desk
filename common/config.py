"""
Shared configuration for the AI Support Desk.

Values come from the .env file (see .env.example).
"""

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# --- Database ---------------------------------------------------------------
# A relative DB_PATH is resolved against the project root, so the servers can
# be started from any working directory.
_default_db_path = PROJECT_ROOT / "database" / "support.db"
_env_db_path = os.getenv("DB_PATH")
if _env_db_path:
    _candidate = Path(_env_db_path)
    DB_PATH = str(_candidate if _candidate.is_absolute() else (PROJECT_ROOT / _candidate).resolve())
else:
    DB_PATH = str(_default_db_path)

# --- JWT (shared secret between backend and MCP server) ---------------------
# The FastAPI backend SIGNS tokens at login, the MCP server VERIFIES them.
# The secret comes ONLY from JWT_SECRET in .env - there is deliberately no default value in the code.
JWT_SECRET = os.getenv("JWT_SECRET", "")
if len(JWT_SECRET) < 32:
    raise RuntimeError(
        "JWT_SECRET is missing or shorter than 32 characters. Set it in the .env file in the project root.\n"
        'Generate one with:  python3 -c "import secrets; print(secrets.token_urlsafe(48))"'
    )
JWT_ALGORITHM = "HS256"
JWT_ISSUER = "ai-support-desk"          # who issued the token (our backend)
JWT_AUDIENCE = "ai-support-desk-mcp"    # who the token is meant for (the MCP server)
JWT_EXPIRY_MINUTES = int(os.getenv("JWT_EXPIRY_MINUTES", "60"))

# --- Servers ----------------------------------------------------------------
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))
MCP_PORT = int(os.getenv("MCP_PORT", "8001"))
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", f"http://127.0.0.1:{MCP_PORT}/mcp")

# --- LLM (OpenAI via LangChain) -----------------------------------------------
# ChatOpenAI reads the API key itself from OPENAI_API_KEY (load_dotenv above puts it in the environment).
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")