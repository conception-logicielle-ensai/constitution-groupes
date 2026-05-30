import os
import secrets
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from typing import Annotated
from database import init_db, get_db

load_dotenv()

ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "change-me")

security = HTTPBasic()

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

init_db()


@app.get("/", response_class=HTMLResponse)
def index(request: Request, success: bool = False):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "success": success, "form": {}, "member_count": 2, "errors": []},
    )


@app.post("/submit", response_class=HTMLResponse)
async def submit(
    request: Request,
    project_name: Annotated[str, Form()],
    member_count: Annotated[int, Form()],
):
    form = await request.form()

    members = []
    for i in range(1, member_count + 1):
        first = str(form.get(f"first_name_{i}") or "").strip()
        last = str(form.get(f"last_name_{i}") or "").strip()
        if first and last:
            members.append((first, last))

    errors = []
    if not project_name.strip():
        errors.append("Le nom du projet est obligatoire.")
    if len(members) < 2:
        errors.append("Le groupe doit contenir au moins 2 membres avec nom et prénom remplis.")
    if len(members) > 4:
        errors.append("Le groupe ne peut pas dépasser 4 membres.")

    if errors:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "errors": errors, "form": dict(form), "member_count": member_count},
            status_code=422,
        )

    db = get_db()
    cursor = db.execute("INSERT INTO groups (project_name) VALUES (?)", (project_name.strip(),))
    group_id = cursor.lastrowid
    db.executemany(
        "INSERT INTO members (group_id, first_name, last_name) VALUES (?, ?, ?)",
        [(group_id, first, last) for first, last in members],
    )
    db.commit()
    db.close()

    return RedirectResponse(url="/?success=true", status_code=303)


def require_admin(credentials: Annotated[HTTPBasicCredentials, Depends(security)]):
    ok_user = secrets.compare_digest(credentials.username.encode(), ADMIN_USER.encode())
    ok_pass = secrets.compare_digest(credentials.password.encode(), ADMIN_PASSWORD.encode())
    if not (ok_user and ok_pass):
        raise HTTPException(status_code=401, detail="Accès refusé", headers={"WWW-Authenticate": "Basic"})


@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request, _: Annotated[None, Depends(require_admin)]):
    db = get_db()
    groups = db.execute(
        "SELECT id, project_name, created_at FROM groups ORDER BY created_at DESC"
    ).fetchall()
    data = []
    for group in groups:
        members = db.execute(
            "SELECT first_name, last_name FROM members WHERE group_id = ?", (group["id"],)
        ).fetchall()
        data.append({"group": group, "members": members})
    db.close()
    return templates.TemplateResponse("admin.html", {"request": request, "data": data})
