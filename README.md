# E-Commerce Portal API (Test Fixture for `sample_srs_v1.pdf`)

A minimal runnable FastAPI service built against `docs/srs_samples/sample_srs_v1.pdf` to test AutoTestGen AI's **Codebase-Grounded Test Generation**, **Live PyTest Execution**, and **SRS vs Code Mismatch Detection**.

## Implemented SRS Mapping

| Requirement | Endpoint | Behavior in This Fixture | Expected AutoTestGen Outcome |
| :--- | :--- | :--- | :--- |
| **REQ-001** | `POST /users/register` | Validates email, username, strong password (`8+` chars, upper/lower/digit/special), `age >= 18`, returns `201 Created` + `user_id` | `MATCH` (tests pass) |
| **REQ-002** | `POST /auth/login` | Validates credentials, returns `200 OK` + `auth_token`, `401` on invalid credentials | `MATCH` (tests pass) |
| **REQ-003** | `GET /users/profile` | **Intentionally omitted** | `MISSING_IN_CODE` (404 if tested) |
| **REQ-004** | `POST /cart/items` | **Intentional bug:** checks Bearer token and returns `200` + `cart_total_items`, but does **not** enforce `1 <= quantity <= 10` | `BUG_FOUND` (happy path passes; boundary/negative quantity tests fail) |

## Run Locally

```bash
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8001 --reload
```

Interactive Swagger UI will be available at `http://127.0.0.1:8001/docs`.

## How to Test in AutoTestGen AI

1. Upload `docs/srs_samples/sample_srs_v1.pdf` as the **SRS Document**.
2. Select **Codebase .zip** and upload `ecommerce_portal_v1.zip`.
3. (Optional) Start this server on `http://127.0.0.1:8001` and pass that URL in **Live Target URL**, or leave it blank to let AutoTestGen run tests in-process via `TestClient`.
4. For **V1 → V2 Evolution testing**, upload `docs/srs_samples/sample_srs_v2.pdf` next (with `SRS-Only (Skip)` so V1's codebase is inherited) to see V2 drift detection (`age >= 21`, `two_factor_code`, `quantity 1..5`).
