Mock SaaS API for REST_API_OAuth2_Integration_Project

Endpoints

- POST /oauth/token
  - Body: {"client_id": "my_client", "client_secret": "secret"}
  - Response: {"access_token": "<jwt>", "expires_in": 3600}

- GET /customers
  - Headers: Authorization: Bearer <token>
  - Query params:
    - cursor (int, default 0) - index into the result set
    - page_size (int, default 25)
    - modified_after (ISO datetime) - filter for incremental sync
  - Response: {"data": [...], "next_cursor": <int|null>}

- GET /health
  - Simple health check

Run

1. Install dependencies: pip install -r requirements.txt
2. Start server: uvicorn api_server.main:app --host 0.0.0.0 --port 8000

Notes

- The server generates 500 customers on startup.
- Rate limit: 100 requests per minute per client IP.
