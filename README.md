# HealthMate

HealthMate is a full-stack web application that lets users upload a medical
document (an image such as a lab report), automatically extract the text using
OCR, and generate a simple structured summary of the detected information.
Users can register, log in securely, and manage their own private history of
processed reports.

> **Disclaimer:** HealthMate is an educational software project for document
> processing. It does **not** provide medical diagnosis, medical advice, or
> treatment recommendations. All generated summaries are informational only.

---

## Features

- User registration and login
- JWT-based authentication for protected endpoints
- Medical document upload (PNG / JPG / JPEG)
- OCR text extraction using Tesseract
- Structured document summarization using plain Python text processing
- Report history for each user
- Secure, user-specific report access (users can only see their own reports)
- Clean REST API that is easy to test with Postman

---

## Tech Stack

- **Python**
- **Flask** (web framework)
- **Flask-CORS** (allow the frontend to call the API)
- **SQLAlchemy** (ORM)
- **SQLite** (database)
- **Flask-JWT-Extended** (JWT authentication)
- **Werkzeug** (secure password hashing + filenames)
- **Tesseract OCR** + **pytesseract** + **Pillow** (text extraction)
- **HTML / CSS / Vanilla JavaScript** (frontend)

---

## Architecture

```
Frontend (HTML/CSS/JS)
        |
        v
Flask REST API
        |
        v
Authentication (JWT)
        |
        v
OCR Service (Tesseract)
        |
        v
Report Processing (Python text processing)
        |
        v
SQLAlchemy (ORM)
        |
        v
SQLite (database)
```

The request flow for uploading a report:

```
User -> Frontend -> Flask REST API -> Auth check -> OCR -> Summary -> Database -> JSON response -> Frontend
```

---

## Project Structure

```
healthmate/
├── backend/
│   ├── app.py                # App factory, health check, error handlers
│   ├── config.py             # Configuration loaded from environment variables
│   ├── models.py             # SQLAlchemy models: User and Report
│   ├── requirements.txt      # Python dependencies
│   ├── .env.example          # Example environment variables
│   ├── routes/
│   │   ├── auth_routes.py     # /api/auth/register, /api/auth/login
│   │   └── report_routes.py   # /api/reports/... (protected)
│   ├── services/
│   │   ├── ocr_service.py     # Image -> text extraction (Tesseract)
│   │   └── report_service.py  # Text -> structured summary
│   ├── tests/
│   │   └── test_app.py        # Backend tests (pytest)
│   └── uploads/               # Uploaded files (ignored by git)
├── frontend/
│   ├── index.html            # Landing page
│   ├── login.html            # Login page
│   ├── register.html         # Register page
│   ├── dashboard.html        # Dashboard (upload + history)
│   ├── styles.css            # Styling
│   └── app.js                # All frontend logic
├── README.md
├── POSTMAN_TESTING.md
├── INTERVIEW_GUIDE.md
├── sample_data.md
└── .gitignore
```

---

## API Endpoints

| Method | Endpoint                  | Auth required | Description                          |
|--------|---------------------------|---------------|--------------------------------------|
| GET    | `/api/health`             | No            | Health check                         |
| POST   | `/api/auth/register`      | No            | Create a new account                 |
| POST   | `/api/auth/login`         | No            | Log in and receive a JWT token       |
| POST   | `/api/reports/upload`     | **Yes**       | Upload a document, run OCR, save it  |
| GET    | `/api/reports`            | **Yes**       | List the current user's reports      |
| GET    | `/api/reports/<id>`       | **Yes**       | View one report (must be owner)      |
| DELETE | `/api/reports/<id>`       | **Yes**       | Delete one report (must be owner)    |

Protected endpoints require an `Authorization: Bearer <token>` header, where
`<token>` is the JWT returned by `/api/auth/login`.

---

## Installation

These steps use **Windows** commands. macOS/Linux equivalents are noted where
relevant.

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd healthmate
```

### 2. Create a virtual environment

```bash
cd backend
python -m venv venv
```

### 3. Activate the virtual environment

Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

Windows (CMD):

```cmd
venv\Scripts\activate.bat
```

macOS / Linux:

```bash
source venv/bin/activate
```

### 4. Install requirements

```bash
pip install -r requirements.txt
```

### 5. Install and configure Tesseract OCR

Tesseract is a separate program (pytesseract is only a Python wrapper).

- **Windows:** download the installer from
  https://github.com/UB-Mannheim/tesseract/wiki and install it. Make sure the
  installation folder (e.g. `C:\Program Files\Tesseract-OCR`) is on your system
  `PATH`.
- **macOS:** `brew install tesseract`
- **Linux:** `sudo apt install tesseract-ocr`

Verify the installation:

```bash
tesseract --version
```

If Tesseract is not installed, the app still runs, but uploading a document
returns a clear error explaining how to install it.

### 6. Create your `.env` file

Copy the example and edit the values:

```bash
copy .env.example .env      # Windows
# cp .env.example .env      # macOS / Linux
```

### 7. Start the Flask server

```bash
python app.py
```

The API will be available at `http://127.0.0.1:5000`.

### 8. Open the frontend

Open `frontend/index.html` in your browser (double-click it, or use a simple
static server). The frontend talks to the backend at `http://127.0.0.1:5000`.

### 9. Test the application

1. Register an account.
2. Log in.
3. Upload an image of a document.
4. View the extracted text and generated summary.

---

## Running Tests

From the `backend` folder (with the virtual environment activated):

```bash
pytest
```

---

## Screenshots

_Add your screenshots here later._

- **Landing page:** `![Landing](screenshots/landing.png)`
- **Register page:** `![Register](screenshots/register.png)`
- **Login page:** `![Login](screenshots/login.png)`
- **Dashboard:** `![Dashboard](screenshots/dashboard.png)`

---

## Disclaimer

HealthMate is an educational software project for document processing. It does
not provide medical diagnosis, medical advice, or treatment recommendations.
The structured summaries are generated by simple text processing and are for
informational purposes only.
