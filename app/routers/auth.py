from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.status import HTTP_303_SEE_OTHER
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.auth import AuthService
from app.config import TEMPLATES_DIR

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
# disable template caching to avoid unhashable request objects in cache keys
templates.env.cache = {}


@router.get("/register")
def register_get(request: Request):
    return templates.TemplateResponse(request, "auth/register.html", {"request": request})


@router.post("/register")
def register_post(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    service = AuthService(db)
    if service.get_by_username(username):
        return templates.TemplateResponse(request, "auth/register.html", {"request": request, "error": "Username already exists"})
    user = service.create_user(username, password)
    request.session["user_id"] = user.id
    return RedirectResponse("/dashboard", status_code=HTTP_303_SEE_OTHER)


@router.get("/login")
def login_get(request: Request):
    return templates.TemplateResponse(request, "auth/login.html", {"request": request})


@router.post("/login")
def login_post(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    service = AuthService(db)
    user = service.get_by_username(username)
    if not user or not service.verify_password(password, user.password_hash):
        return templates.TemplateResponse(request, "auth/login.html", {"request": request, "error": "Invalid credentials"})
    request.session["user_id"] = user.id
    return RedirectResponse("/dashboard", status_code=HTTP_303_SEE_OTHER)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=HTTP_303_SEE_OTHER)
