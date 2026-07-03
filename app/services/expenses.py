from sqlalchemy.orm import Session
from app import models
from typing import List


class ExpenseService:
    def __init__(self, db: Session):
        self.db = db

    def create_expense(self, user_id: int, data) -> models.Expense:
        expense = models.Expense(user_id=user_id, title=data.title, amount=data.amount, category=data.category, date=data.date, description=data.description)
        self.db.add(expense)
        self.db.commit()
        self.db.refresh(expense)
        return expense

    def get_expenses(self, user_id: int) -> List[models.Expense]:
        return self.db.query(models.Expense).filter(models.Expense.user_id == user_id).order_by(models.Expense.date.desc()).all()

    def get(self, expense_id: int):
        return self.db.query(models.Expense).filter(models.Expense.id == expense_id).first()

    def update(self, expense_id: int, data):
        expense = self.get(expense_id)
        if not expense:
            return None
        for k, v in data.items():
            setattr(expense, k, v)
        self.db.commit()
        self.db.refresh(expense)
        return expense

    def delete(self, expense_id: int) -> bool:
        expense = self.get(expense_id)
        if not expense:
            return False
        self.db.delete(expense)
        self.db.commit()
        return True
