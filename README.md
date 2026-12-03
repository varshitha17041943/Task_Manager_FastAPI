# TaskFlow — Full-Stack Task Manager

A full-stack task tracking web application built with **Python, FastAPI, MySQL (`mysql-connector-python`), Jinja2, HTML, and CSS** with live progress metrics, status toggling, search, and full CRUD management.

## Features

- **Task Summary Dashboard:** Real-time counts of total, completed, and pending tasks.
- **Full CRUD & Quick Toggle:** Create tasks, toggle completion status with one click, edit task descriptions, and delete completed items.
- **Search & Status Filtering:** Search tasks by ID or keyword and filter by `All`, `Pending`, or `Completed`.
- **MySQL Persistence:** Uses `mysql-connector-python` with parameterized SQL queries against the `fastapi_taskmanager` database.

## Tech Stack

- **Backend:** Python, FastAPI
- **Database:** MySQL (`mysql-connector-python`)
- **Frontend:** Jinja2 Templates, HTML5, CSS3

## Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/varshitha17041943/fastapi_taskmanager.git](https://github.com/varshitha17041943/fastapi_taskmanager.git)
   cd fastapi_taskmanager
   ```

2. **Create and activate a virtual environment & install dependencies:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure MySQL:**
   Create a MySQL database named `fastapi_taskmanager` and update `password` in `connect_mysql()` inside `main.py`.

4. **Run the application:**
   Note: Because the FastAPI instance in `main.py` is named `api`, run:
   ```bash
   uvicorn main:api --reload
   ```
   Open `http://127.0.0.1:8000` in your browser.