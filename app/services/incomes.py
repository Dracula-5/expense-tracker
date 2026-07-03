from sqlalchemy.orm import Session
from app import models
from typing import List


class IncomeService:
    def __init__(self, db: Session):
        self.db = db

    def create_income(self, user_id: int, data) -> models.Income:
        income = models.Income(user_id=user_id, title=data.title, amount=data.amount, category=data.category, date=data.date, description=data.description)
        self.db.add(income)
        self.db.commit()
        self.db.refresh(income)
        return income

    def get_incomes(self, user_id: int) -> List[models.Income]:
        return self.db.query(models.Income).filter(models.Income.user_id == user_id).order_by(models.Income.date.desc()).all()

    def get(self, income_id: int):
        return self.db.query(models.Income).filter(models.Income.id == income_id).first()

    def update(self, income_id: int, data):
        income = self.get(income_id)
        if not income:
            return None
        for k, v in data.items():
            setattr(income, k, v)
        self.db.commit()
        self.db.refresh(income)
        return income

    def delete(self, income_id: int) -> bool:
        income = self.get(income_id)
        if not income:
            return False
        self.db.delete(income)
        self.db.commit()
        return True
