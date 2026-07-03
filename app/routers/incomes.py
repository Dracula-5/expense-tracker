from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_303_SEE_OTHER
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.incomes import IncomeService
from app.schemas import IncomeCreate
from app.config import TEMPLATES_DIR

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
# disable template caching to avoid unhashable request objects in cache keys
templates.env.cache = {}


def get_current_user(request: Request):
    return request.session.get("user_id")


@router.get("/incomes")
def list_incomes(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = IncomeService(db)
    incomes = service.get_incomes(user_id)
    return templates.TemplateResponse(request, "incomes/list.html", {"request": request, "incomes": incomes})


@router.get("/incomes/new")
def new_income(request: Request):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    return templates.TemplateResponse(request, "incomes/form.html", {"request": request, "action": "Create"})


@router.post("/incomes")
def create_income(request: Request, title: str = Form(...), amount: float = Form(...), category: str = Form(...), date: str = Form(...), description: str = Form(""), db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = IncomeService(db)
    data = IncomeCreate(title=title, amount=amount, category=category, date=date, description=description)
    service.create_income(user_id, data)
    return RedirectResponse("/incomes", status_code=HTTP_303_SEE_OTHER)


@router.get("/incomes/{income_id}/edit")
def edit_income(request: Request, income_id: int, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = IncomeService(db)
    income = service.get(income_id)
    if not income or income.user_id != user_id:
        return RedirectResponse("/incomes")
    return templates.TemplateResponse(request, "incomes/form.html", {"request": request, "income": income, "action": "Edit"})


@router.post("/incomes/{income_id}")
def update_income(request: Request, income_id: int, title: str = Form(...), amount: float = Form(...), category: str = Form(...), date: str = Form(...), description: str = Form(""), db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = IncomeService(db)
    income = service.get(income_id)
    if not income or income.user_id != user_id:
        return RedirectResponse("/incomes")
    service.update(income_id, {"title": title, "amount": amount, "category": category, "date": date, "description": description})
    return RedirectResponse("/incomes", status_code=HTTP_303_SEE_OTHER)


@router.post("/incomes/{income_id}/delete")
def delete_income(request: Request, income_id: int, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = IncomeService(db)
    service.delete(income_id)
    return RedirectResponse("/incomes", status_code=HTTP_303_SEE_OTHER)
