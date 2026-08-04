# Testing HealthMate with Postman

This guide walks you through testing every endpoint using Postman. It is
written for someone new to REST API testing.

**Before you start:** make sure the backend is running:

```bash
cd backend
python app.py
```

The API base URL is:

```
http://127.0.0.1:5000
```

---

## What is a JWT and why do I need it?

Some endpoints are **protected**. To use them, you must first log in. Login
returns a **JWT** (a long text token). You then send that token with every
protected request using a header:

```
Authorization: Bearer <your-token-here>
```

Postman has a built-in way to do this (see step 3).

---

## 1. Register a user

- **Method:** `POST`
- **URL:** `http://127.0.0.1:5000/api/auth/register`
- **Body:** select **raw** and **JSON**, then paste:

```json
{
  "name": "Test User",
  "email": "test@example.com",
  "password": "password123"
}
```

**Expected response (201 Created):**

```json
{
  "message": "Account created successfully.",
  "user": {
    "id": 1,
    "name": "Test User",
    "email": "test@example.com",
    "created_at": "..."
  }
}
```

If you register the same email twice, you get **409 Conflict**.

---

## 2. Log in

- **Method:** `POST`
- **URL:** `http://127.0.0.1:5000/api/auth/login`
- **Body:** raw JSON:

```json
{
  "email": "test@example.com",
  "password": "password123"
}
```

**Expected response (200 OK):**

```json
{
  "message": "Login successful.",
  "access_token": "eyJhbGciOi...",
  "user": { "id": 1, "name": "Test User", "email": "test@example.com" }
}
```

---

## 3. Copy the JWT token

Copy the value of `access_token` from the login response.

In Postman, for each protected request:

1. Open the **Authorization** tab.
2. Set **Type** to **Bearer Token**.
3. Paste the token into the **Token** field.

(Alternatively, add a header manually:
`Authorization: Bearer eyJhbGciOi...`)

---

## 4. Upload a report (protected)

- **Method:** `POST`
- **URL:** `http://127.0.0.1:5000/api/reports/upload`
- **Authorization:** Bearer Token (from step 3)
- **Body:** select **form-data**, then add one field:
  - **Key:** `file`
  - Change the key type from **Text** to **File** (dropdown next to the key).
  - **Value:** choose a PNG/JPG image of a document.

**Expected response (201 Created):**

```json
{
  "message": "Report processed successfully",
  "report": {
    "id": 1,
    "filename": "blood_report.png",
    "extracted_text": "...",
    "summary": "...",
    "uploaded_at": "..."
  }
}
```

If Tesseract is not installed, you get a **400** with clear installation
instructions instead of a crash.

---

## 5. Get all reports (protected)

- **Method:** `GET`
- **URL:** `http://127.0.0.1:5000/api/reports`
- **Authorization:** Bearer Token

**Expected response (200 OK):**

```json
{
  "reports": [
    {
      "id": 1,
      "filename": "blood_report.png",
      "summary": "...",
      "uploaded_at": "..."
    }
  ]
}
```

Reports are returned newest first.

---

## 6. Get a single report by ID (protected)

- **Method:** `GET`
- **URL:** `http://127.0.0.1:5000/api/reports/1`
- **Authorization:** Bearer Token

**Expected response (200 OK):**

```json
{
  "report": {
    "id": 1,
    "filename": "blood_report.png",
    "extracted_text": "...",
    "summary": "...",
    "uploaded_at": "..."
  }
}
```

If the report does not exist or belongs to another user, you get **404**.

---

## 7. Delete a report (protected)

- **Method:** `DELETE`
- **URL:** `http://127.0.0.1:5000/api/reports/1`
- **Authorization:** Bearer Token

**Expected response (200 OK):**

```json
{
  "message": "Report deleted successfully."
}
```

---

## 8. Health check (no auth needed)

- **Method:** `GET`
- **URL:** `http://127.0.0.1:5000/api/health`

**Expected response (200 OK):**

```json
{
  "status": "healthy",
  "service": "HealthMate API"
}
```

---

## Common errors you might see

| Status | Meaning                          | Likely cause                          |
|--------|----------------------------------|---------------------------------------|
| 400    | Bad request                      | Missing field, bad file type          |
| 401    | Unauthorized                     | Missing/invalid/expired JWT, bad login |
| 404    | Not found                        | Report does not exist or not yours    |
| 409    | Conflict                         | Email already registered              |
| 413    | Payload too large                | File larger than 5 MB                 |
