# REST API OAuth2 Integration Project

Enterprise REST API Integration Framework

OAuth2 + Pagination + Rate Limiting + Incremental Synchronization

## Objective

Build a reusable API integration framework that simulates a real-world SaaS connector.

The framework should:

- Authenticate using OAuth2
- Retrieve data from a protected API
- Handle pagination
- Handle rate limits
- Implement retry/backoff
- Perform incremental synchronization
- Land data into Bronze storage
- Transform data into Silver datasets
- Generate operational logs and metrics

## Architecture

Plain Text

1┌──────────────────┐
2│ OAuth2 Server │
3│ FastAPI │
4└────────┬─────────┘
5│
6Access Token
7│
8▼
9┌──────────────────┐
10│ Protected API │
11│ Customers API │
12└────────┬─────────┘
13│
14│ Pagination
15│ Rate Limits
16▼
17┌──────────────────┐
18│ Python Connector │
19└────────┬─────────┘
20│
21Raw JSON Files
22│
23▼
24┌──────────────────┐
25│ Bronze Layer │
26└────────┬─────────┘
27│
28PySpark
29│
30▼
31┌──────────────────┐
32│ Silver Layer │
33└────────┬─────────┘
34│
35▼
36Analytics Tables

## Skills Covered

Role Requirements

✅ REST APIs

✅ OAuth2

✅ JWT

✅ Pagination

✅ Rate Limiting

✅ Retry Patterns

✅ Incremental Loading

✅ Source Integration

✅ Data Synchronization

✅ PySpark

✅ Delta Lake Concepts

✅ Cloud Data Integration

---

## Phase 1 - Create Mock SaaS API

**Goal**

Become the API provider.

Use FastAPI.

Install:

```
pip install fastapi uvicorn pyjwt
```

Create OAuth Endpoint

Endpoint:

POST /oauth/token

Input: JSON

```
{
  "client_id": "my_client",
  "client_secret": "secret"
}
```

Response: JSON

```
{
  "access_token": "...",
  "expires_in": 3600
}
```

Generate JWT tokens.

Create Customers Endpoint

Endpoint:

GET /customers

Protected using:

HTTP

Authorization: Bearer <token>

Return: JSON

```
{
  "data": [...],
  "next_cursor": 254
}
```

Create: 500 customer records

modified_date column

Example: JSON

```
{
  "customer_id": 101,
  "name": "Customer A",
  "email": "a@test.com",
  "modified_at": "2025-08-01"
}
```

---

## Phase 2 - Implement Pagination

**Goal**

Simulate enterprise APIs.

API should return:

25 records per call

Request:

GET /customers?cursor=50

Response: JSON

```
{
  "data": [...],
  "next_cursor": 754
}
```

Client should continue until:

```
{
  "next_cursor": null
}
```

---

## Phase 3 - Implement Rate Limiting

**Goal**

Simulate real vendor APIs.

Rule:

100 requests per minute

When limit exceeds:

HTTP 429 Too Many Requests

Response: JSON

```
{
  "message": "Rate limit exceeded"
}
```

---

## Phase 4 - Build Connector

**Goal**

Become the consumer.

Create:

```
connector.py
```

Workflow:

1. Get Token
2. Call API
3. Check Pagination
4. Get Next Page
5. Store Results

---

## Phase 5 - Retry & Backoff

Implement:

```
1 2 9 2 5 0 0 3 5 0 2 4 5 0 3 5 5 0 4
```

Use exponential backoff:

1. Attempt 1 → wait 1 sec
2. Attempt 2 → wait 2 sec
3. Attempt 3 → wait 4 sec
4. Attempt 4 → wait 8 sec

Interview question: How do you handle unreliable APIs? Use this implementation.

---

## Phase 6 - Incremental Sync

**Goal**

Load only changed records.

Create:

```
last_sync.json
```

Example:

```
{
  "last_sync": "2025-08-01T10:00:00"
}
```

Request:

GET /customers?modified_after=timestamp

Return only changed rows.

Workflow:

1. Initial Load
2. Store Timestamp
3. Next Run
4. Retrieve Only Changes

Exactly how production integrations work.

---

## Phase 7 - Logging

Create:

```
logs/
```

Capture:

- Request Timestamp
- API Endpoint
- Status Code
- Retries
- Records Retrieved
- Execution Duration

Example:

```
2025-08-01 10:15:00  GET /customers  200 OK  425 records
```

---

## Phase 8 - Schema Validation

Install:

```
pip install pydantic
```

Create model: Python

Customer

Validate:

- customer_id
- name
- email
- modified_at

Bad records:

- Reject
- Log Failure
- Continue Processing

---

## Phase 9 - Bronze Layer

Store raw response.

Folder:

```
bronze/
```

Structure:

```
bronze/2/2025/3/08/4data.json
```

Keep original payload. No transformations.

---

## Phase 10 - Silver Layer (PySpark)

Install:

```
pip install pyspark
```

Read Bronze: JSON

Transform:

- Trim columns
- Remove duplicates
- Standardize dates
- Add audit columns

Output:

```
silver/customers
```

---

## Phase 11 - Monitoring Metrics

Generate: JSON

```
{
  "records_loaded": 500,
  "pages_processed": 20,
  "failed_records": 3,
  "api_calls": 21,
  "retry_count": 27
}
```

Save:

```
metrics.json
```

---

## GitHub Repository Structure

```
enterprise-api-integration-framework
│
├── api_server
│   ├── oauth.py
│   ├── customers.py
│
├── connector
│   ├── auth.py
│   ├── extractor.py
│   ├── pagination.py
│   ├── sync.py
│
├── bronze

├── silver

├── logs

├── metrics

├── configs

├── notebooks

└── README.md
```

---

## Resume Project Entry

Enterprise REST API Integration Framework

Personal Project | Aug 2026

- Developed a reusable REST API integration framework implementing OAuth2 authentication, JWT token management, cursor-based pagination, rate-limit handling, and retry/backoff strategies for enterprise SaaS data ingestion.
- Designed incremental synchronization workflows using watermark-based extraction patterns, reducing unnecessary API calls and enabling efficient change capture.
- Built schema validation, structured logging, operational metrics, and fault-tolerant ingestion capabilities to support production-style integration workloads.
- Implemented Bronze-Silver ingestion processing using PySpark, standardizing raw API payloads into analytics-ready datasets for downstream reporting and consumption.

## Interview Story

When asked: "Tell me about a source integration project."

Use this flow:

1. OAuth2 Authentication
2. JWT Token
3. REST API Calls
4. Pagination
5. Rate Limit Handling
6. Incremental Sync
7. Bronze Landing
8. PySpark Transformation
9. Silver Dataset

That answers a large portion of the Cloud Data Integration Engineer requirements with one project.

---

## Next Steps

- Save this file as REST_API_OAuth2_Integration_Project.md in the repo (done).
- Would you like to run a demo implementation now (API server + connector), or prefer step-by-step implementation and explanations?
