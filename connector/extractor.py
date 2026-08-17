import requests
import time
import json
from typing import Optional, Dict, Any, List
from pathlib import Path
from .pagination import next_cursor_from_response, page_size_from_args

REPO_ROOT = Path(__file__).resolve().parents[1]
BRONZE_DIR = REPO_ROOT / "bronze"
AUTH = None


class APIClient:
    def __init__(self, token: str, base_url: str = "http://localhost:8000"):
        self.token = token
        self.base_url = base_url.rstrip("/")
        self.headers = {"Authorization": f"Bearer {self.token}"}

    def get_customers_page(self, cursor: Optional[int] = None, page_size: Optional[int] = None, modified_after: Optional[str] = None) -> Dict[str, Any]:
        params = {}
        if cursor is not None:
            params["cursor"] = cursor
        if page_size is not None:
            params["page_size"] = page_size
        if modified_after is not None:
            params["modified_after"] = modified_after
        resp = requests.get(f"{self.base_url}/customers", headers=self.headers, params=params, timeout=10)
        # Let caller handle status codes (429 retries etc.)
        return {"status_code": resp.status_code, "json": resp.json() if resp.content else {}}


def save_raw_response(page_json: Dict[str, Any], cursor: Optional[int]):
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    ts = int(time.time())
    filename = BRONZE_DIR / f"customers_cursor_{cursor or 0}_{ts}.json"
    with open(filename, "w", encoding="utf-8") as fh:
        json.dump(page_json, fh, indent=2)
    return filename


if __name__ == "__main__":
    # simple smoke run (requires token)
    print("Extractor module ready")
