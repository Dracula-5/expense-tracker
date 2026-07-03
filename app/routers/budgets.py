from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_303_SEE_OTHER
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.budgets import BudgetService
from app.schemas import BudgetCreate
from app.config import TEMPLATES_DIR

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
# disable template caching to avoid unhashable request objects in cache keys
templates.env.cache = {}


def get_current_user(request: Request):
    return request.session.get("user_id")


@router.get("/budgets")
def list_budgets(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = BudgetService(db)
    budgets = service.get_budgets(user_id)
    return templates.TemplateResponse(request, "budgets/list.html", {"request": request, "budgets": budgets})


@router.get("/budgets/new")
def new_budget(request: Request):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    return templates.TemplateResponse(request, "budgets/form.html", {"request": request, "action": "Create"})


@router.post("/budgets")
def create_budget(request: Request, category: str = Form(...), amount: float = Form(...), month: str = Form(...), description: str = Form(""), db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = BudgetService(db)
    data = BudgetCreate(category=category, amount=amount, month=month, description=description)
    service.create_budget(user_id, data)
    return RedirectResponse("/budgets", status_code=HTTP_303_SEE_OTHER)


@router.post("/budgets/{budget_id}/delete")
def delete_budget(request: Request, budget_id: int, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = BudgetService(db)
    service.delete(budget_id)
    return RedirectResponse("/budgets", status_code=HTTP_303_SEE_OTHER)
