import requests
from typing import Dict, Any
from pathlib import Path
import os

# Use relative path for configs and token cache (repo-root relative)
REPO_ROOT = Path(__file__).resolve().parents[1]
TOKEN_CACHE = REPO_ROOT / "connector" / "token_cache.json"

OAUTH_TOKEN_URL = os.getenv("OAUTH_TOKEN_URL", "http://localhost:8000/oauth/token")
CLIENT_ID = os.getenv("OAS_CLIENT_ID", "my_client")
CLIENT_SECRET = os.getenv("OAS_CLIENT_SECRET", "secret")


def fetch_token() -> Dict[str, Any]:
    """Request an access token from the OAuth2 server and return the token JSON."""
    resp = requests.post(OAUTH_TOKEN_URL, json={"client_id": CLIENT_ID, "client_secret": CLIENT_SECRET}, timeout=10)
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    print(fetch_token())
