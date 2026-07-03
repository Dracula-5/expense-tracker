from sqlalchemy.orm import Session
from app import models
from typing import List


class BudgetService:
    def __init__(self, db: Session):
        self.db = db

    def create_budget(self, user_id: int, data) -> models.Budget:
        budget = models.Budget(user_id=user_id, category=data.category, amount=data.amount, month=data.month, description=data.description)
        self.db.add(budget)
        self.db.commit()
        self.db.refresh(budget)
        return budget

    def get_budgets(self, user_id: int) -> List[models.Budget]:
        return self.db.query(models.Budget).filter(models.Budget.user_id == user_id).order_by(models.Budget.month.desc()).all()

    def get(self, budget_id: int):
        return self.db.query(models.Budget).filter(models.Budget.id == budget_id).first()

    def update(self, budget_id: int, data):
        budget = self.get(budget_id)
        if not budget:
            return None
        for k, v in data.items():
            setattr(budget, k, v)
        self.db.commit()
        self.db.refresh(budget)
        return budget

    def delete(self, budget_id: int) -> bool:
        budget = self.get(budget_id)
        if not budget:
            return False
        self.db.delete(budget)
        self.db.commit()
        return True

    def remaining(self, budget: models.Budget, user_id: int):
        expenses = self.db.query(models.Expense).filter(models.Expense.user_id==user_id, models.Expense.category==budget.category, models.Expense.date.startswith(budget.month)).all()
        spent = sum(e.amount for e in expenses)
        return round(budget.amount - spent, 2)
