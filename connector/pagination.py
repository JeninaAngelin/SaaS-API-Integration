from typing import Optional, Dict, Any

PAGE_SIZE_DEFAULT = 25


def next_cursor_from_response(resp_json: Dict[str, Any]) -> Optional[int]:
    """Extract next_cursor from API response JSON."""
    return resp_json.get("next_cursor")


def page_size_from_args(page_size: Optional[int]) -> int:
    return page_size or PAGE_SIZE_DEFAULT
