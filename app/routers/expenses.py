from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_303_SEE_OTHER
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.expenses import ExpenseService
from app.schemas import ExpenseCreate
from app.config import TEMPLATES_DIR

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
# disable template caching to avoid unhashable request objects in cache keys
templates.env.cache = {}


def get_current_user(request: Request):
    user_id = request.session.get("user_id")
    return user_id


@router.get("/expenses")
def list_expenses(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = ExpenseService(db)
    expenses = service.get_expenses(user_id)
    return templates.TemplateResponse(request, "expenses/list.html", {"request": request, "expenses": expenses})


@router.get("/expenses/new")
def new_expense(request: Request):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    return templates.TemplateResponse(request, "expenses/form.html", {"request": request, "action": "Create"})


@router.post("/expenses")
def create_expense(request: Request, title: str = Form(...), amount: float = Form(...), category: str = Form(...), date: str = Form(...), description: str = Form(""), db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = ExpenseService(db)
    data = ExpenseCreate(title=title, amount=amount, category=category, date=date, description=description)
    service.create_expense(user_id, data)
    return RedirectResponse("/expenses", status_code=HTTP_303_SEE_OTHER)


@router.get("/expenses/{expense_id}/edit")
def edit_expense(request: Request, expense_id: int, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = ExpenseService(db)
    expense = service.get(expense_id)
    if not expense or expense.user_id != user_id:
        return RedirectResponse("/expenses")
    return templates.TemplateResponse(request, "expenses/form.html", {"request": request, "expense": expense, "action": "Edit"})


@router.post("/expenses/{expense_id}")
def update_expense(request: Request, expense_id: int, title: str = Form(...), amount: float = Form(...), category: str = Form(...), date: str = Form(...), description: str = Form(""), db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = ExpenseService(db)
    expense = service.get(expense_id)
    if not expense or expense.user_id != user_id:
        return RedirectResponse("/expenses")
    service.update(expense_id, {"title": title, "amount": amount, "category": category, "date": date, "description": description})
    return RedirectResponse("/expenses", status_code=HTTP_303_SEE_OTHER)


@router.post("/expenses/{expense_id}/delete")
def delete_expense(request: Request, expense_id: int, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = ExpenseService(db)
    service.delete(expense_id)
    return RedirectResponse("/expenses", status_code=HTTP_303_SEE_OTHER)
