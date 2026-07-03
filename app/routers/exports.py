from fastapi import APIRouter, Request, Depends
from fastapi.responses import StreamingResponse, RedirectResponse
from sqlalchemy.orm import Session
import csv
import io
from app.database import get_db
from app.services.expenses import ExpenseService
import pandas as pd
from io import BytesIO

router = APIRouter()


def get_current_user(request: Request):
    return request.session.get("user_id")


@router.get("/export/expenses.csv")
def export_expenses(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = ExpenseService(db)
    rows = service.get_expenses(user_id)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "date", "title", "category", "amount", "description"])
    for r in rows:
        writer.writerow([r.id, r.date, r.title, r.category, r.amount, r.description])
    buf.seek(0)
    return StreamingResponse(buf, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=expenses.csv"})


@router.get("/export/expenses.xlsx")
def export_expenses_xlsx(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login")
    service = ExpenseService(db)
    rows = service.get_expenses(user_id)
    data = [{"id": r.id, "date": r.date, "title": r.title, "category": r.category, "amount": r.amount, "description": r.description} for r in rows]
    df = pd.DataFrame(data)
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="expenses")
    buf.seek(0)
    return StreamingResponse(buf, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=expenses.xlsx"})
