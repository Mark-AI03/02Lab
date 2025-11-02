# ProfileSphere

ProfileSphere is a polished Flask web application that lets users register, log in, manage rich profile data, search the database, and export records to PDF—all wrapped in a modern 3D-inspired interface. It is designed for hands-on devops and full‑stack practice, demonstrating how to stitch together authentication, forms, persistence, PDF generation, and automated testing within a single project.

---

## ✨ Key Capabilities

- **User accounts:** secure registration and login powered by Werkzeug password hashing.
- **Profile dashboard:** authenticated users can capture personal data (name, age, email, DOB, work, school) and persist it in SQLite.
- **PDF export:** the search page generates downloadable PDFs of saved profiles via ReportLab.
- **Admin controls:** the Manage Users console lists every account, supports single deletions, and can purge the database in one click.
- **Delightful UI:** glassmorphism styling, animated navigation, form validation helpers, and 3D card tilt add a modern feel.
- **Confidence via tests:** a pytest suite covers the main user journeys (auth, dashboard, PDF export, admin actions).

---

## 🧱 Tech Stack

| Layer            | Tools / Libraries                                                  |
|------------------|--------------------------------------------------------------------|
| Web framework    | [Flask](https://flask.palletsprojects.com/)                        |
| Database         | [SQLite](https://www.sqlite.org/) via [Flask-SQLAlchemy](https://flask-sqlalchemy.palletsprojects.com/) |
| Auth utilities   | [Werkzeug](https://werkzeug.palletsprojects.com/) password hashing |
| PDF generation   | [ReportLab](https://www.reportlab.com/dev/install/)                |
| Front-end        | HTML5, CSS (custom), vanilla JavaScript                            |
| Testing          | [pytest](https://docs.pytest.org/)                                 |

---

## 🗂 Project Structure

```
lab02/
├── app.py                # Flask application, models, and routes
├── templates/            # Jinja2 templates (login, register, dashboard, search, manage users)
├── static/
│   ├── css/main.css      # Shared styling, glassmorphism, responsive grid
│   └── js/main.js        # Form validation, loading states, 3D card tilt, password toggle
├── instance/
│   └── app.db            # SQLite database (created automatically on first run)
├── tests/
│   └── test_app.py       # Pytest functional tests
├── pyproject.toml        # Dependencies and pytest config
└── README.md             # Project documentation (this file)
```

---

## 🚀 Getting Started

### 1. Prerequisites

- Python 3.12 (works with any modern 3.x version)
- [uv](https://github.com/astral-sh/uv) or another virtual environment manager

### 2. Install dependencies

```bash
uv sync        # or: pip install -r requirements.txt (if you prefer pip)
```

### 3. Initialize the database

Flask creates `instance/app.db` automatically when the app starts. If you want a clean slate, delete that file before launching.

### 4. Run the development server

```bash
uv run python app.py
```

Then browse to <http://127.0.0.1:5000/>. You’ll be redirected to the registration page on first launch.

---

## 💡 Using the Application

### Register

1. Open **Register** (default landing page).
2. Choose a unique username and strong password.
3. Submit to create the account; you’ll be redirected to **Login**.

### Log In

1. Visit **Login**.
2. Enter credentials and submit.
3. You’ll land on **Dashboard** with your user ID pre-filled.

### Manage Your Profile

1. While logged in, use the **Dashboard** form to add personal details.
2. Submit to persist the profile. A success message confirms the save.

### Search & Export

1. Navigate to **Search**.
2. Enter a profile’s ID, first name, and last name.
3. Submit to generate a downloadable PDF snapshot of that profile.

### Manage Users (Admin Console)

1. Go to **Manage Users**.
2. Click **Display Users** to list all accounts.
3. Use **Delete** next to a row to remove a single user (and their profile).
4. Hit **Delete All Users** to clear the entire database; the current session is reset automatically.

---

## 🧪 Running Tests

Functional tests live in `tests/test_app.py`.

```bash
uv run pytest
```

The suite covers:

- Registration → login redirects
- Dashboard authentication requirements and data persistence
- PDF generation from saved profiles
- Manage Users listing, single deletion, and bulk deletion

Note: SQLAlchemy emits deprecation warnings about `Query.get`; they’re harmless but can be addressed by using `db.session.get` (already done in the app).

---

## 🛠 Troubleshooting

| Issue | Fix |
|-------|-----|
| **`ModuleNotFoundError: app` during tests** | Ensure `tests/test_app.py` manipulates `sys.path` (already included). |
| **`UnmappedInstanceError` when deleting users** | Restart after applying the relationship/cascade changes shipped with this README (guarantees user-profile 1:1 mapping). |
| **Database not updating** | Delete `instance/app.db` and restart the server to recreate a clean database. |
| **PDF opens blank** | Confirm the profile data was saved and that the search form is using matching ID + names. |

---

## 📌 Roadmap Ideas

- Add role-based authentication to restrict the Manage Users console.
- Introduce client-side confirmation dialogs for destructive actions.
- Replace PDF generation with a templated solution (WeasyPrint, xhtml2pdf) for richer formatting.
- Dockerize the project for reproducible deployments.

---

## 📄 License

This project is intended for educational and lab use. Adapt freely for your own coursework or prototypes.

---

Happy profiling! If you extend the project, consider adding your improvements to the README so future you (and teammates) remember how it all fits together.
