# 💊 Medicine Reminder App

A simple, beginner-friendly web application to help users keep track of
their medicines and get reminded when it's time to take them.

Built with:
- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python (Flask)
- **Database:** SQLite

---

## ✨ Features

- **User Authentication** — Register, log in, and log out securely
  (passwords are hashed, never stored as plain text).
- **Dashboard** — See a welcome message and all your medicine reminders
  in one place.
- **Medicine Management** — Add, edit, delete, and view details for each
  medicine.
- **Live Reminders** — The dashboard checks the current time in your
  browser and:
  - Shows an on-page banner when a medicine becomes due.
  - Highlights **overdue** medicines in red.
  - Highlights medicines that are **due now** in orange.
  - Optionally shows a browser notification (if you allow it).

---

## 📁 Project Structure

```
MedicineReminderApp/
├── app.py                  # Main Flask application (routes, database logic)
├── requirements.txt        # Python dependencies
├── README.md                # This file
├── database.db              # SQLite database (created automatically on first run)
├── static/
│   ├── css/
│   │   └── style.css       # All styling (blue & white theme)
│   ├── js/
│   │   └── script.js       # Live reminder logic
│   └── images/              # (empty, for future use — logos, icons, etc.)
├── templates/
│   ├── base.html            # Shared layout (navbar, flash messages, footer)
│   ├── index.html           # Home / landing page
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── add_medicine.html
│   ├── edit_medicine.html
│   └── view_medicine.html
└── instance/                 # (Flask convention folder, not used directly here)
```

---

## 🚀 How to Run the Project

### 1. Make sure Python is installed
You'll need **Python 3.8 or newer**. Check with:
```bash
python --version
```

### 2. (Recommended) Create a virtual environment
This keeps this project's packages separate from other Python projects
on your computer.

```bash
python -m venv venv
```

Activate it:
- **Windows:** `venv\Scripts\activate`
- **macOS / Linux:** `source venv/bin/activate`

### 3. Install the dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```

You should see output similar to:
```
 * Running on http://127.0.0.1:5000
```

### 5. Open it in your browser
Go to:
```
http://127.0.0.1:5000
```

That's it! The SQLite database file (`database.db`) is created
automatically the first time you run the app — you don't need to set up
any database manually.

---

## 🧭 How to Use the App

1. **Register** a new account from the home page.
2. **Log in** with your email and password.
3. On the **Dashboard**, click **"+ Add New Medicine"** to create a
   reminder — enter the medicine name, dosage, date, time, and any notes.
4. Your reminders appear as cards on the dashboard:
   - Cards turn **orange** when the scheduled time is within 15 minutes.
   - Cards turn **red** once the scheduled time has passed (overdue).
   - A banner appears at the top of the page when something becomes due.
5. Use **Edit** or **Delete** on any card to update or remove a reminder,
   or **View** to see its full details.
6. Click **Logout** when you're done.

---

## 🔒 A Note on Security (for learning)

- Passwords are hashed using Werkzeug's `generate_password_hash` /
  `check_password_hash` — the actual password is never stored.
- Each medicine is linked to the `user_id` of the person who created it,
  and every database query double-checks this, so users can only see
  and manage their own medicines.
- Flask's `session` (a signed cookie) is used to remember who is logged in.

This project is built for **learning purposes**. If you plan to deploy
it publicly, you should also add things like CSRF protection, HTTPS,
environment-based secret keys, and stronger input validation.

---

## 🛠️ Troubleshooting

| Problem | Likely Fix |
|---|---|
| `ModuleNotFoundError: No module named 'flask'` | Run `pip install -r requirements.txt` again, and make sure your virtual environment is activated. |
| Port 5000 already in use | Stop whatever else is using port 5000, or run `app.run(debug=True, port=5001)` in `app.py` and open `http://127.0.0.1:5001` instead. |
| Changes to templates/CSS not showing | Make sure the Flask server is still running with `debug=True` (it auto-reloads), and hard-refresh your browser (Ctrl+Shift+R). |
| Database looks "stuck" with old data | Stop the app, delete `database.db`, and restart `python app.py` — a fresh database will be created. |

---

## 📚 What You Can Learn From This Project

- How Flask routes, templates (Jinja2), and sessions work together.
- How to safely store passwords using hashing.
- How to structure SQL queries with SQLite in Python.
- How to protect routes so only logged-in users can access them
  (`@login_required` decorator).
- How to use plain JavaScript to add live, dynamic behavior to a page
  without any frontend framework.

Happy learning! 🎓
