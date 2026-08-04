# HealthMate - Interview Guide (for you)

This file explains the whole project in very simple language so you can
confidently talk about it in a software / backend engineering interview.

---

## What is HealthMate?

HealthMate is a web application where a user can:

1. Register an account and log in.
2. Upload a picture of a medical document (like a lab report).
3. Have the app read the text from the image using OCR.
4. Get a simple, structured summary of the detected information.
5. Save and later view or delete their own reports.

It does **not** diagnose anything. It only reads and organizes text. Always
say this clearly: it is a **document processing** tool, not a medical tool.

---

## Why did I build it?

To demonstrate real backend engineering skills in one project:

- Building a **REST API** with **Flask**.
- **User authentication** with **JWT** and secure password hashing.
- **Database** design and access with **SQLAlchemy** ORM.
- Working with an external tool (**Tesseract OCR**) through a clean service.
- Basic **data processing** in Python.
- Connecting a simple **frontend** to a backend API.

---

## Architecture (how the pieces fit together)

```
Frontend (HTML/CSS/JS)
   -> Flask REST API (routes)
      -> Authentication check (JWT)
         -> Service layer (OCR + summary)
            -> Database (SQLAlchemy + SQLite)
```

- The **frontend** is what the user sees. It sends requests.
- The **API** receives requests and decides what to do.
- The **service layer** holds the "real work" (OCR, summarizing). Keeping this
  separate from the routes makes the code cleaner and easier to test.
- The **database** stores users and reports.

**Example flow (upload):** user picks a file -> frontend sends it to
`/api/reports/upload` with the JWT -> backend checks the token -> OCR service
reads the text -> report service builds a summary -> the report is saved in the
database -> the backend sends JSON back -> the frontend shows it.

---

## What is Flask?

Flask is a lightweight Python web framework. It lets you map URLs to Python
functions. When a request comes to a URL, Flask runs the matching function and
sends back a response (in our case, JSON).

---

## What is a REST API?

REST is a common style for building web APIs. Key ideas:

- You interact with **resources** (like `users` and `reports`) through URLs.
- You use standard **HTTP methods** (GET, POST, DELETE) to say what you want.
- Data is usually exchanged as **JSON**.

Example: `GET /api/reports` means "give me the list of reports."

---

## What is JSON?

JSON (JavaScript Object Notation) is a simple text format for data made of
key-value pairs, like:

```json
{ "name": "Test User", "email": "test@example.com" }
```

It is easy for both humans and programs to read, so APIs use it to send data.

---

## What is JWT?

JWT (JSON Web Token) is a signed token used for authentication. In HealthMate:

1. The user logs in with email + password.
2. The backend **verifies the password**.
3. If correct, the backend **creates a token** that contains the user's id and
   is signed with a secret key.
4. The **frontend stores the token** and sends it with every protected request
   as `Authorization: Bearer <token>`.
5. The backend **verifies the token's signature** on each request. If valid, it
   knows which user is calling and runs the **protected endpoint**.

The server does not need to store sessions; the token itself proves identity.

---

## What is password hashing?

We never store the real password. Instead we run it through a one-way function
(hashing) and store the result. When the user logs in, we hash the entered
password and compare it to the stored hash. Even if the database leaks, the
real passwords are not exposed. We use Werkzeug's `generate_password_hash` and
`check_password_hash`.

---

## What is SQLAlchemy? (ORM explained simply)

SQLAlchemy is an **ORM** (Object-Relational Mapper). An ORM lets you work with
database tables as **Python classes** and rows as **Python objects**, instead
of writing raw SQL.

- The `User` class maps to the `users` table.
- `User.query.filter_by(email=email).first()` runs a SELECT for you.
- `db.session.add(user)` + `db.session.commit()` runs an INSERT.

Benefits: less boilerplate, safer (helps avoid SQL injection), and easy to
switch databases later.

---

## Why SQLite?

SQLite is a small, file-based database with zero setup. It is perfect for a
learning project or a demo because there is no separate server to install.

Because we use SQLAlchemy, moving to **PostgreSQL** for a real, multi-user
deployment is mostly a config change: you would change the `DATABASE_URL` to a
PostgreSQL connection string. The Python code stays the same. PostgreSQL
handles concurrent writes and larger scale better than SQLite.

---

## What is OCR?

OCR (Optical Character Recognition) turns an image of text into actual text.

In HealthMate:

```
Image file -> Pillow loads the image -> Tesseract reads the pixels
           -> recognized characters -> a Python string
```

`pytesseract` is a Python wrapper that calls the Tesseract program. Tesseract
must be installed separately on the machine.

---

## Authentication vs Authorization

- **Authentication** = "Who are you?" (verifying identity). In HealthMate,
  logging in and checking the JWT is authentication.
- **Authorization** = "Are you allowed to do this?" (checking permissions). In
  HealthMate, checking that a report belongs to the logged-in user before
  showing or deleting it is authorization.

Example: Bob is authenticated (valid token), but he is **not authorized** to
view Alice's report, so he gets a 404.

---

## HTTP Methods (using HealthMate endpoints)

- **GET** – read data, no changes. Example: `GET /api/reports` lists reports.
- **POST** – create or submit data. Example: `POST /api/auth/register` creates
  a user; `POST /api/reports/upload` creates a report.
- **DELETE** – remove data. Example: `DELETE /api/reports/1` deletes report 1.

---

## HTTP Status Codes

- **200 OK** – request succeeded (e.g. login, get reports).
- **201 Created** – a new resource was created (register, upload).
- **400 Bad Request** – the client sent something invalid (missing field, bad
  file type).
- **401 Unauthorized** – not logged in, bad login, or invalid/expired token.
- **404 Not Found** – the resource does not exist (or is not yours).
- **409 Conflict** – conflicts with existing data (duplicate email).
- **500 Internal Server Error** – something went wrong on the server.

---

## Database relationships

HealthMate has a **one-to-many** relationship:

- One **User** can have **many Reports**.
- Each **Report** belongs to exactly **one User**.

This is done with a **foreign key**: `Report.user_id` points to `User.id`. In
SQLAlchemy we also declare `db.relationship`, so `user.reports` gives all of a
user's reports, and `report.user` gives the owner. We use `cascade` so deleting
a user also deletes their reports.

---

## Security (what I did and why)

- **Password hashing** – passwords are never stored in plain text.
- **JWT** – stateless authentication; the token proves who the user is.
- **Environment variables** – secrets (secret keys, database URL) live in a
  `.env` file that is never committed to GitHub.
- **File validation** – only PNG/JPG/JPEG are accepted, with a max size (5 MB).
- **Secure filenames** – `secure_filename` plus a random prefix, so the user's
  original filename can never overwrite files or escape the upload folder.
- **Ownership checks** – every report query is filtered by the current user's
  id, so users can only access their own data.

---

## Common Interview Questions (with short answers)

1. **What does HealthMate do?**
   It lets users upload a medical document image, extracts the text with OCR,
   generates a simple structured summary, and stores reports per user. It is
   for document processing only, not diagnosis.

2. **What is Flask and why did you use it?**
   A lightweight Python web framework. It is simple and great for building a
   small REST API without a lot of setup.

3. **What is a REST API?**
   An API style where you act on resources through URLs using HTTP methods
   (GET/POST/DELETE) and exchange JSON.

4. **How does authentication work here?**
   Login verifies the password, then issues a signed JWT. The frontend sends
   that token on protected requests; the backend verifies it each time.

5. **Why hash passwords instead of storing them?**
   Hashing is one-way, so even if the database leaks, the real passwords are
   not revealed. We compare hashes at login.

6. **What is the difference between authentication and authorization?**
   Authentication verifies identity; authorization verifies permissions. We
   check the token (authentication) and that the report belongs to the user
   (authorization).

7. **What is an ORM?**
   A tool that maps database tables to classes and rows to objects, so you work
   in Python instead of writing raw SQL. We use SQLAlchemy.

8. **Why SQLite? Could you use PostgreSQL?**
   SQLite needs no setup and is great for demos. Because we use SQLAlchemy,
   switching to PostgreSQL is mostly changing the `DATABASE_URL`.

9. **How do you prevent one user from seeing another's data?**
   Every report query is filtered by `user_id` from the JWT. If it does not
   match, we return 404.

10. **How does OCR work in your project?**
    Pillow opens the image, pytesseract calls Tesseract, and Tesseract returns
    the recognized text as a Python string.

11. **What happens if Tesseract is not installed?**
    The OCR service catches that and returns a clear 400 error with install
    instructions instead of crashing.

12. **How do you handle file uploads safely?**
    Validate the extension, enforce a max size, use `secure_filename`, and add
    a random prefix so files cannot overwrite each other or escape the folder.

13. **What are HTTP status codes and give examples?**
    Numbers describing the result: 200 OK, 201 Created, 400 Bad Request, 401
    Unauthorized, 404 Not Found, 409 Conflict, 500 Server Error.

14. **How do you keep secrets out of the code?**
    They live in environment variables loaded from a `.env` file, which is in
    `.gitignore` and never committed.

15. **What is the application factory pattern?**
    `create_app()` builds and configures the Flask app. It makes testing easy
    because you can create an app with test settings.

16. **What are Blueprints in Flask?**
    A way to group related routes (like all auth routes) into a module and
    register them on the app. It keeps the code organized.

17. **How did you structure the code and why?**
    Routes handle HTTP, services handle logic (OCR, summary), models handle the
    database. Separation of concerns makes it readable and testable.

18. **How does the summary generation work?**
    Plain Python text processing with a regex that looks for lines like
    "Name value unit (range)". If nothing structured is found, it returns a
    cleaned preview. It never invents values or gives a diagnosis.

19. **How did you test the backend?**
    With pytest and an in-memory SQLite database, covering health, register,
    login, duplicates, invalid login, and protected endpoints.

20. **What would you improve for production?**
    Use PostgreSQL, a production WSGI server (e.g. gunicorn), token refresh,
    rate limiting, HTTPS, storing uploads in cloud storage, and stronger
    secret management.
