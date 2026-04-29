# LibrarySys — Library Management System

A desktop application built with Python + Tkinter + SQLite that provides full library management functionality including book cataloguing, member registration, book lending/returns, and fine calculation.

---

## Tech Stack

| Layer       | Technology              |
|-------------|-------------------------|
| UI          | Python Tkinter (ttk)    |
| Database    | SQLite (via stdlib)     |
| Testing     | pytest                  |
| Version Control | Git + GitHub        |

---

## Project Structure

```
tkinter_app/
├── app/
│   ├── __init__.py
│   ├── main.py               # Entry point
│   ├── views/
│   │   ├── login.py          # Login window
│   │   ├── dashboard.py      # Main window / tab host
│   │   ├── books.py          # Add / Edit / Remove Books tab
│   │   ├── members.py        # Member Registration tab
│   │   ├── lending.py        # Book Lending tab
│   │   ├── returns.py        # Book Return tab
│   │   ├── inventory.py      # Inventory Reports tab
│   │   └── fines.py          # Fine Calculation tab
│   ├── models/
│   │   ├── database.py       # DB init & connection
│   │   ├── user.py           # Admin model (CRUD)
│   │   ├── book.py           # Book model (CRUD)
│   │   ├── member.py         # Member model (CRUD)
│   │   └── lending.py        # Lending/Return model
│   ├── services/
│   │   ├── auth.py           # Authentication service
│   │   └── library.py        # Library business logic
│   └── utils/
│       ├── style.py          # Theme constants & widget helpers
│       └── validators.py     # Input validation functions
├── tests/
│   ├── conftest.py           # In-memory DB fixture
│   ├── test_services/
│   │   ├── test_auth.py
│   │   ├── test_library.py
│   │   └── test_validators.py
│   └── test_views/
└── requirements.txt
```

---

## Setup & Run

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/library-management-system.git
cd library-management-system/tkinter_app
```

### 2. Create a Virtual Environment (recommended)
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app/main.py
```

**Default credentials:** `admin` / `admin123`

---

## Running Tests

```bash
# From the tkinter_app/ directory:
pytest tests/ -v

# With coverage report:
pytest tests/ -v --cov=app --cov-report=term-missing
```

---

## Features

| UI Screen         | Operations            |
|-------------------|-----------------------|
| Login             | Authenticate admin    |
| Books             | Add, Edit, Delete, Search books |
| Members           | Register, Edit, Remove, Search members |
| Lend Book         | Issue book to member, set due date |
| Returns           | Process returns, auto-calculate fine |
| Inventory Reports | Stats dashboard + full history |
| Fines             | View fines, mark paid |

---

## Design Principles Applied

### 1. Refactoring
- Extracted repeated widget-creation code into `style.py` helpers (`scrolled_tree`, `labelled_entry`, `populate_tree`)
- Models split into single-responsibility classes (`BookModel`, `MemberModel`, `LendingModel`)
- `LibraryService` removed direct DB calls from views — views only call service methods

### 2. Clean Coding
- Descriptive names: `validate_isbn`, `decrement_available`, `get_overdue`
- No magic numbers: constants defined in `style.py` (`FINE_PER_DAY`, `PAD_M`, colour names)
- Functions do one thing: e.g. `validate_email` only validates email format
- Docstrings on all public methods

### 3. Unit Testing (pytest)
- 40+ tests covering services, models, and validators
- In-memory SQLite via `conftest.py` fixture — tests are isolated and fast
- Both happy-path and edge-case scenarios tested

### 4. Version Control (GitHub)
See the branching workflow below.

### 5. SQLite Database
- Single `library.db` file auto-created on first run
- Foreign keys enforced (`PRAGMA foreign_keys = ON`)
- Tables: `admins`, `books`, `members`, `lendings`

### 6. CRUD Operations
Every entity (Admin, Book, Member, Lending) has full Create / Read / Update / Delete support.

### 7. Input Validation
Centralised in `app/utils/validators.py`; called from both services and views before any DB write.

---

## GitHub Workflow (Branches)

```bash
# Main protected branch
git checkout main

# Feature branches
git checkout -b feature/book-management
git checkout -b feature/member-registration
git checkout -b feature/lending-system
git checkout -b feature/fine-calculation
git checkout -b feature/unit-tests

# After work is done on a feature branch:
git add .
git commit -m "feat: add book CRUD operations"
git push origin feature/book-management

# Open Pull Request → review → merge into main
```

**Collaborator:** Add `shah7008` via  
GitHub → Settings → Collaborators → Add people → `shah7008`

---

## Database Schema

```sql
admins   (id, username UNIQUE, password, created_at)
books    (id, title, author, isbn UNIQUE, genre, total_copies, available_copies, added_at)
members  (id, name, email UNIQUE, phone, address, registered_at)
lendings (id, book_id FK, member_id FK, lent_at, due_date, returned_at, fine_amount, fine_paid)
```
