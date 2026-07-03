from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session

from app.config import SECRET_KEY, STATIC_DIR, TEMPLATES_DIR
from app.database import engine, Base, get_db
from app.routers import auth, expenses, incomes, budgets, exports, analytics
from app.services.expenses import ExpenseService
from app.services.incomes import IncomeService
from app.services.budgets import BudgetService


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

app.include_router(auth.router)
app.include_router(expenses.router)
app.include_router(incomes.router)
app.include_router(budgets.router)
app.include_router(exports.router)
app.include_router(analytics.router)


@app.get("/")
def root(request: Request):
    user_id = request.session.get("user_id")
    if user_id:
        return RedirectResponse(url="/dashboard")
    return RedirectResponse(url="/login")


@app.get("/dashboard")
def dashboard(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login")
    exp_svc = ExpenseService(db)
    inc_svc = IncomeService(db)
    bud_svc = BudgetService(db)
    expenses = exp_svc.get_expenses(user_id)
    incomes = inc_svc.get_incomes(user_id)
    budgets = bud_svc.get_budgets(user_id)
    total_exp = sum(e.amount for e in expenses)
    total_inc = sum(i.amount for i in incomes)
    balance = round(total_inc - total_exp, 2)
    recent = expenses[:5]
    return templates.TemplateResponse(request, "dashboard.html", {"request": request, "expenses": expenses, "incomes": incomes, "budgets": budgets, "total_exp": total_exp, "total_inc": total_inc, "balance": balance, "recent": recent})
