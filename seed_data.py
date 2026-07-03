"""
Script to seed the database with test users and expense history
"""
from datetime import datetime
from app.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.expense import Expense
from app.models.income import Income
from app.models.budget import Budget
from app.services.auth import AuthService

# Create tables
Base.metadata.create_all(bind=engine)
db = SessionLocal()

try:
    # Clear existing data
    db.query(Expense).delete()
    db.query(Income).delete()
    db.query(Budget).delete()
    db.query(User).delete()
    db.commit()
    print("✅ Cleared existing data")

    # Create users
    users_data = [
        {"username": "john", "password": "password123"},
        {"username": "jane", "password": "password123"},
        {"username": "alice", "password": "password123"},
    ]

    users = {}
    auth_service = AuthService(db)
    
    for user_data in users_data:
        user = auth_service.create_user(user_data["username"], user_data["password"])
        users[user_data["username"]] = user
        print(f"✅ Created user: {user_data['username']}")

    # Add expense history for John (6 months of data)
    print("\n📊 Adding expense history for John...")
    john = users["john"]
    base_date = datetime.now()
    
    # January
    for day in [5, 12, 18, 25]:
        exp = Expense(
            user_id=john.id,
            title="Lunch",
            category="Food",
            amount=15.50 + (day % 5),
            description=f"Lunch on day {day}",
            date=datetime(base_date.year, 1, day).strftime("%Y-%m-%d")
        )
        db.add(exp)
    
    exp = Expense(
        user_id=john.id,
        title="Bus Pass",
        category="Transport",
        amount=45.00,
        description="Monthly bus pass",
        date=datetime(base_date.year, 1, 1).strftime("%Y-%m-%d")
    )
    db.add(exp)
    
    # February
    for day in [3, 10, 17, 24]:
        exp = Expense(
            user_id=john.id,
            title="Groceries",
            category="Food",
            amount=18.75 + (day % 4),
            description="Grocery shopping",
            date=datetime(base_date.year, 2, day).strftime("%Y-%m-%d")
        )
        db.add(exp)
    
    exp = Expense(
        user_id=john.id,
        title="Movie",
        category="Entertainment",
        amount=25.00,
        description="Movie tickets",
        date=datetime(base_date.year, 2, 14).strftime("%Y-%m-%d")
    )
    db.add(exp)
    
    # March
    for day in [2, 9, 16, 23, 30]:
        exp = Expense(
            user_id=john.id,
            title="Dinner",
            category="Food",
            amount=12.50 + (day % 6),
            description="Dinner",
            date=datetime(base_date.year, 3, day).strftime("%Y-%m-%d")
        )
        db.add(exp)
    
    exp = Expense(
        user_id=john.id,
        title="Electricity",
        category="Utilities",
        amount=89.99,
        description="Electricity bill",
        date=datetime(base_date.year, 3, 1).strftime("%Y-%m-%d")
    )
    db.add(exp)
    
    # April
    for day in [7, 14, 21, 28]:
        exp = Expense(
            user_id=john.id,
            title="Restaurant",
            category="Food",
            amount=20.00 + (day % 5),
            description="Restaurant",
            date=datetime(base_date.year, 4, day).strftime("%Y-%m-%d")
        )
        db.add(exp)
    
    # May
    for day in [5, 15, 20, 27]:
        exp = Expense(
            user_id=john.id,
            title="Clothes",
            category="Shopping",
            amount=55.75,
            description="Clothes shopping",
            date=datetime(base_date.year, 5, day).strftime("%Y-%m-%d")
        )
        db.add(exp)
    
    # June
    exp = Expense(
        user_id=john.id,
        title="Flight",
        category="Travel",
        amount=150.00,
        description="Flight tickets",
        date=datetime(base_date.year, 6, 10).strftime("%Y-%m-%d")
    )
    db.add(exp)
    
    exp = Expense(
        user_id=john.id,
        title="Hotel",
        category="Travel",
        amount=120.00,
        description="Hotel booking",
        date=datetime(base_date.year, 6, 11).strftime("%Y-%m-%d")
    )
    db.add(exp)

    # Add income history for John
    print("💰 Adding income history for John...")
    for month in [1, 2, 3, 4, 5, 6]:
        inc = Income(
            user_id=john.id,
            title="Salary",
            category="Work",
            amount=3500.00,
            description="Monthly salary",
            date=datetime(base_date.year, month, 1).strftime("%Y-%m-%d")
        )
        db.add(inc)
    
    # Add budgets for John
    print("📈 Adding budgets for John...")
    for month in range(1, 7):
        month_str = f"{base_date.year}-{str(month).zfill(2)}"
        for category, limit in [("Food", 300), ("Transport", 100), ("Entertainment", 150), ("Utilities", 150)]:
            budget = Budget(
                user_id=john.id,
                category=category,
                amount=limit,
                month=month_str,
                description=f"{category} budget for {month_str}"
            )
            db.add(budget)

    # Add data for Jane
    print("\n📊 Adding expense history for Jane...")
    jane = users["jane"]
    
    # Jane's expenses for March-June
    for month in [3, 4, 5, 6]:
        for i in range(1, 5):
            exp = Expense(
                user_id=jane.id,
                title="Meal",
                category="Food",
                amount=10.00 + (i * 2),
                description="Meal",
                date=datetime(base_date.year, month, min(i * 7, 28)).strftime("%Y-%m-%d")
            )
            db.add(exp)
        
        # Utilities for each month
        exp = Expense(
            user_id=jane.id,
            title="Internet & Phone",
            category="Utilities",
            amount=75.50,
            description="Internet & Phone",
            date=datetime(base_date.year, month, 1).strftime("%Y-%m-%d")
        )
        db.add(exp)
    
    # Jane's income
    print("💰 Adding income history for Jane...")
    for month in [3, 4, 5, 6]:
        inc = Income(
            user_id=jane.id,
            title="Freelance",
            category="Work",
            amount=2800.00,
            description="Project payment",
            date=datetime(base_date.year, month, 5).strftime("%Y-%m-%d")
        )
        db.add(inc)
    
    # Jane's budgets
    print("📈 Adding budgets for Jane...")
    for month in [3, 4, 5, 6]:
        month_str = f"{base_date.year}-{str(month).zfill(2)}"
        for category, limit in [("Food", 250), ("Utilities", 150), ("Shopping", 200)]:
            budget = Budget(
                user_id=jane.id,
                category=category,
                amount=limit,
                month=month_str,
                description=f"{category} budget for {month_str}"
            )
            db.add(budget)

    # Add data for Alice
    print("\n📊 Adding expense history for Alice...")
    alice = users["alice"]
    
    # Alice's varied expenses
    expenses_data = [
        ("Gym", 50, "Monthly membership", 2),
        ("Food", 800, "Groceries monthly", 4),
        ("Transport", 120, "Car fuel", 3),
        ("Shopping", 200, "Online shopping", 2),
        ("Entertainment", 75, "Concert tickets", 1),
        ("Dining", 300, "Restaurant dinners", 4),
    ]
    
    for month in [3, 4, 5, 6]:
        for category, amount, desc, count in expenses_data:
            for i in range(1, count + 1):
                day = min((i * 7) % 28 + 1, 28)
                exp = Expense(
                    user_id=alice.id,
                    title=desc,
                    category=category,
                    amount=round(amount / count, 2),
                    description=desc,
                    date=datetime(base_date.year, month, day).strftime("%Y-%m-%d")
                )
                db.add(exp)
    
    # Alice's income
    print("💰 Adding income history for Alice...")
    for month in [3, 4, 5, 6]:
        inc = Income(
            user_id=alice.id,
            title="Salary",
            category="Work",
            amount=4200.00,
            description="Monthly salary",
            date=datetime(base_date.year, month, 1).strftime("%Y-%m-%d")
        )
        db.add(inc)
        
        inc = Income(
            user_id=alice.id,
            title="Bonus",
            category="Work",
            amount=500.00,
            description="Performance bonus",
            date=datetime(base_date.year, month, 15).strftime("%Y-%m-%d")
        )
        db.add(inc)
    
    # Alice's budgets
    print("📈 Adding budgets for Alice...")
    for month in [3, 4, 5, 6]:
        month_str = f"{base_date.year}-{str(month).zfill(2)}"
        for category, limit in [("Food", 400), ("Transport", 150), ("Entertainment", 200), ("Shopping", 300), ("Dining", 400), ("Gym", 100)]:
            budget = Budget(
                user_id=alice.id,
                category=category,
                amount=limit,
                month=month_str,
                description=f"{category} budget for {month_str}"
            )
            db.add(budget)

    # Commit all data
    db.commit()
    print("\n✅ Database seeded successfully!")
    print("\n📋 Test Accounts Created:")
    print("   1. john / password123")
    print("   2. jane / password123")
    print("   3. alice / password123")
    print("\n💡 Each account has:")
    print("   - 4-6 months of expense history")
    print("   - Monthly income records")
    print("   - Budget categories with spending limits")

except Exception as e:
    db.rollback()
    print(f"❌ Error seeding database: {e}")
    import traceback
    traceback.print_exc()

finally:
    db.close()
