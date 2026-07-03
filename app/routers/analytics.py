from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from collections import defaultdict
from app.database import get_db
from app.services.expenses import ExpenseService
from app.config import TEMPLATES_DIR

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
# disable template caching to avoid unhashable request objects in cache keys
templates.env.cache = {}


def get_current_user(request: Request):
    return request.session.get("user_id")


@router.get("/analytics")
def analytics_dashboard(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    svc = ExpenseService(db)
    expenses = svc.get_expenses(user_id)
    by_cat = defaultdict(float)
    for e in expenses:
        by_cat[e.category] += e.amount
    categories = list(by_cat.keys())
    values = [round(by_cat[c],2) for c in categories]
    return templates.TemplateResponse(request, "analytics.html", {"request": request, "categories": categories, "values": values})
