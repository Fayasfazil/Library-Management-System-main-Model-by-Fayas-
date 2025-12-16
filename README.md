# NextGen Library Management System

A modern, web-based Library Management System built with Flask, designed with an Agile mindset emphasizing modularity, user experience (UX), and robustness.

## 🚀 Features

- **Dashboard**: Central hub for all library operations.
- **Book Management**: Add new books with detailed metadata.
- **Search**: Find books by author efficiently.
- **Inventory/Stock**: Real-time checking of book availability.
- **Circulation**: Track returns and view overdue books easily.
- **Modern UI**: **Glassmorphism design** with dark mode support for a premium user experience.

## 🛠️ Technology Stack

- **Backend**: Python (Flask)
- **Database**:
  - **MySQL** (Primary, Production)
  - **SQLite** (Fallback, Dev/Testing - _No installation required_)
- **Frontend**: HTML5, CSS3, Bootstrap 5, FontAwesome
- **Styling**: Custom "Glassmorphism" CSS theme

## 🏃‍♂️ How to Run

1. **Install Dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment (Optional)**:

   - Create a `.env` file to set MySQL credentials.
   - If no `.env` or MySQL server is found, the app automatically falls back to a local `library.db` SQLite database.

3. **Run the Application**:
   ```bash
   python app.py
   ```
   Access the app at `http://localhost:5000`.

## 🔄 Agile/Scrum Methodology

This project follows an iterative development approach:

- **Sprint 1 (Foundation)**:

  - [x] Set up Flask structure (`app.py`).
  - [x] Implement database abstraction layer (`get_db_connection`).
  - [x] Create basic templates.

- **Sprint 2 (UX/UI Overhaul)**:

  - [x] Implement "Glassmorphism" design system.
  - [x] Ensure responsive layout for mobile/desktop.
  - [x] Add visual feedback (toasts, alerts).

- **Sprint 3 (Refinement)**:
  - [ ] Add User Authentication (Multi-role).
  - [ ] Add API documentation.
  - [ ] Unit Testing.

## 📂 Project Structure

```
├── app.py                  # Main Application logic (Controller)
├── library.db              # Local SQLite Database (Auto-generated)
├── requirements.txt        # Python dependencies
├── static/
│   └── style.css           # Custom Premium CSS Styles
├── templates/              # HTML Templates (Views)
│   ├── base.html           # Layout master file
│   ├── dashboard.html      # Main menu
│   ├── login.html          # Secure login page
│   └── ... (Feature pages)
└── README.md               # Project Documentation
```

## 👥 Contributors

- **Fayas** - Product Owner / Lead Developer
