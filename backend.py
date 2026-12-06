# from fastapi import FastAPI, HTTPException
# from pydantic import BaseModel
# import mysql.connector
# from datetime import date

# app = FastAPI(title="FastAPI + MySQL Expense Backend")

# def get_db_connection():
#     return mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="root1234",  # 
#         database="smart_expense_db"
#     )

# class Expense(BaseModel):
#     title: str
#     amount: float
#     category: str
#     expense_date: date

# @app.post("/expenses/")
# def create_expense(expense: Expense):
#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor()
#         sql = "INSERT INTO expenses (title, amount, category, expense_date) VALUES (%s, %s, %s, %s)"
#         cursor.execute(sql, (expense.title, expense.amount, expense.category, expense.expense_date))
#         conn.commit()
#         new_id = cursor.lastrowid
#         cursor.close()
#         conn.close()
#         return {"status": "success", "id": new_id, "message": "Data saved permanently in MySQL!"}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/expenses/")
# def read_expenses():
#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor(dictionary=True)
#         cursor.execute("SELECT * FROM expenses ORDER BY id DESC")
#         records = cursor.fetchall()
#         cursor.close()
#         conn.close()
#         return records
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mysql.connector
from datetime import date

app = FastAPI(title="FastAPI + MySQL Expense Backend")

@app.get("/")
def home():
    return {"status": "Backend is live!"}

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "YOUR_MYSQL_PASSWORD"),
        database=os.getenv("DB_NAME", "smart_expense_db")
    )

class Expense(BaseModel):
    title: str
    amount: float
    category: str
    expense_date: date

@app.post("/expenses/")
def create_expense(expense: Expense):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO expenses (title, amount, category, expense_date) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (expense.title, expense.amount, expense.category, expense.expense_date))
        conn.commit()
        new_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return {"status": "success", "id": new_id, "message": "Data saved permanently in MySQL!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/expenses/")
def read_expenses():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM expenses ORDER BY id DESC")
        records = cursor.fetchall()
        cursor.close()
        conn.close()
        return records
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
