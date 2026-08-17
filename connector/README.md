Connector scaffold for REST_API_OAuth2_Integration_Project

Files:
- auth.py: requests an access token from the OAuth2 endpoint
- extractor.py: calls /customers and saves raw JSON to bronze/
- pagination.py: small helpers for pagination
- sync.py: orchestration that pages through the API, handles 429 with exponential backoff, and saves raw pages

Usage:
1. Install requirements: pip install -r requirements.txt
2. Ensure mock API is running (http://localhost:8000)
3. Run: python -m connector.sync

Notes:
- Paths are repository-relative using pathlib so files are portable in the repo.
- Add schema validation and logging in next iterations.
