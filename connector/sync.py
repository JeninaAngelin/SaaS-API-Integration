import time
from typing import Optional
from .auth import fetch_token
from .extractor import APIClient, save_raw_response
from .pagination import page_size_from_args, next_cursor_from_response


def exponential_backoff(attempt: int) -> int:
    return 2 ** (attempt - 1)


def run_sync(modified_after: Optional[str] = None, page_size: Optional[int] = None):
    # Authenticate
    token_resp = fetch_token()
    token = token_resp.get("access_token")
    client = APIClient(token)

    cursor = 0
    page_size = page_size_from_args(page_size)
    pages = 0
    retries = 0

    while True:
        attempt = 1
        while True:
            resp = client.get_customers_page(cursor=cursor, page_size=page_size, modified_after=modified_after)
            status = resp.get("status_code")
            if status == 200:
                break
            if status == 429:
                wait = exponential_backoff(attempt)
                print(f"Rate limited, attempt {attempt}, sleeping {wait}s")
                time.sleep(wait)
                attempt += 1
                retries += 1
                if attempt > 5:
                    raise RuntimeError("Exceeded retry attempts due to rate limiting")
                continue
            # For other errors raise
            resp_json = resp.get("json")
            raise RuntimeError(f"API error: {status} {resp_json}")

        resp_json = resp.get("json")
        # Save raw
        saved = save_raw_response(resp_json, cursor)
        print(f"Saved page to {saved}")

        pages += 1
        next_cursor = next_cursor_from_response(resp_json)
        if next_cursor is None:
            break
        cursor = next_cursor

    print(f"Sync complete: pages={pages}, retries={retries}")


if __name__ == "__main__":
    run_sync()
