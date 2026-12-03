from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from mysql.connector import connect

api = FastAPI()
api.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def connect_mysql():
    conn = connect(
        user="root",
        password="your_sql_password",  # Replace with your local MySQL password
        host="localhost",
        database="fastapi_taskmanager",
    )
    pen = conn.cursor()
    return conn, pen


def init_db():
    conn, pen = connect_mysql()
    pen.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            completed BOOLEAN NOT NULL DEFAULT FALSE
        )
    """)
    conn.commit()
    pen.close()
    conn.close()


init_db()


def row_to_task(row):
    return {"id": int(row[0]), "title": str(row[1]), "completed": bool(row[2])}


# 1. Home / Task Dashboard (View, Search & Filter Tasks)
@api.get("/", response_class=HTMLResponse)
def home(request: Request, search: str = "", filter_status: str = "all", error: str = ""):
    conn, pen = connect_mysql()
    pen.execute("SELECT id, title, completed FROM tasks ORDER BY id ASC")
    all_tasks = [row_to_task(row) for row in pen.fetchall()]
    pen.close()
    conn.close()

    total_count = len(all_tasks)
    completed_count = sum(1 for t in all_tasks if t["completed"])
    pending_count = total_count - completed_count

    filtered_tasks = all_tasks
    if search.strip():
        s = search.strip().lower()
        filtered_tasks = [
            t for t in filtered_tasks
            if s in t["title"].lower() or s == str(t["id"])
        ]

    if filter_status == "completed":
        filtered_tasks = [t for t in filtered_tasks if t["completed"]]
    elif filter_status == "pending":
        filtered_tasks = [t for t in filtered_tasks if not t["completed"]]

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "tasks": filtered_tasks,
            "total_count": total_count,
            "completed_count": completed_count,
            "pending_count": pending_count,
            "search": search,
            "filter_status": filter_status,
            "error": error,
        },
    )


# 2. Create New Task
@api.post("/create")
def task_create(
    id: int = Form(...),
    title: str = Form(...),
    completed: str = Form("0"),
):
    clean_title = title.strip()
    is_completed = True if completed == "1" else False

    conn, pen = connect_mysql()
    pen.execute("SELECT id FROM tasks WHERE id = %s", (id,))
    if pen.fetchone():
        pen.close()
        conn.close()
        return RedirectResponse(
            url=f"/?error=Task+ID+{id}+already+exists.+Use+a+unique+ID.",
            status_code=303,
        )

    pen.execute(
        "INSERT INTO tasks (id, title, completed) VALUES (%s, %s, %s)",
        (id, clean_title, is_completed),
    )
    conn.commit()
    pen.close()
    conn.close()
    return RedirectResponse(url="/", status_code=303)


# 3. Quick Toggle Task Completed/Pending Status
@api.post("/toggle/{task_id}")
def toggle_task(task_id: int):
    conn, pen = connect_mysql()
    pen.execute("SELECT completed FROM tasks WHERE id = %s", (task_id,))
    row = pen.fetchone()
    if row is not None:
        new_status = not bool(row[0])
        pen.execute("UPDATE tasks SET completed = %s WHERE id = %s", (new_status, task_id))
        conn.commit()
    pen.close()
    conn.close()
    return RedirectResponse(url="/", status_code=303)


# 4. Edit Task Page & Update Submission
@api.get("/edit/{task_id}", response_class=HTMLResponse)
def edit_task_page(request: Request, task_id: int):
    conn, pen = connect_mysql()
    pen.execute("SELECT id, title, completed FROM tasks WHERE id = %s", (task_id,))
    row = pen.fetchone()
    pen.close()
    conn.close()

    if not row:
        return RedirectResponse(url="/", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="edit_task.html",
        context={"task": row_to_task(row)},
    )


@api.post("/update/{task_id}")
def update_task(
    task_id: int,
    title: str = Form(...),
    completed: str = Form("0"),
):
    clean_title = title.strip()
    is_completed = True if completed == "1" else False

    conn, pen = connect_mysql()
    if clean_title:
        pen.execute(
            "UPDATE tasks SET title = %s, completed = %s WHERE id = %s",
            (clean_title, is_completed, task_id),
        )
        conn.commit()
    pen.close()
    conn.close()
    return RedirectResponse(url="/", status_code=303)


# 5. Delete Task
@api.post("/delete/{task_id}")
def delete_onetask(task_id: int):
    conn, pen = connect_mysql()
    pen.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    conn.commit()
    pen.close()
    conn.close()
    return RedirectResponse(url="/", status_code=303)