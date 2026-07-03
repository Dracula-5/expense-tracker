from sqlalchemy.orm import Session
from passlib.context import CryptContext
from datetime import datetime
from app import models

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def get_by_username(self, username: str):
        return self.db.query(models.User).filter(models.User.username == username).first()

    def create_user(self, username: str, password: str):
        hashed = pwd_context.hash(password)
        user = models.User(username=username, password_hash=hashed, created_at=datetime.utcnow())
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def verify_password(self, plain: str, hashed: str) -> bool:
        return pwd_context.verify(plain, hashed)
