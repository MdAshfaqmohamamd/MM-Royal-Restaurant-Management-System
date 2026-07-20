# main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sqlite3
from datetime import datetime
, date

app = FastAPI(title="MM Royal Backend Engine")

# Database setup
def init_db():
    conn = sqlite3.connect("restaurant_sales.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT,
            quantity INTEGER,
            amount REAL,
            payment_mode TEXT,
            order_type TEXT,
            order_date TEXT,
            order_time TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

class OrderItem(BaseModel):
    item_name: str
    quantity: int
    amount: float

class OrderPayload(BaseModel):
    items: List[OrderItem]
    payment_mode: str  # 'Cash' or 'Online'
    order_type: str    # 'Dining' or 'Parcel'

@app.post("/api/orders")
def place_order(payload: OrderPayload):
    try:
        conn = sqlite3.connect("restaurant_sales.db")
        cursor = conn.cursor()
        current_date = datetime.now().strftime("%Y-%m-%d")
        current_time = datetime.now().strftime("%H:%M:%S")
        
        for item in payload.items:
            cursor.execute("""
                INSERT INTO orders (item_name, quantity, amount, payment_mode, order_type, order_date, order_time)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (item.item_name, item.quantity, item.amount, payload.payment_mode, payload.order_type, current_date, current_time))
            
        conn.commit()
        conn.close()
        return {"status": "success", "message": "Order tracked successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics")
def get_analytics(target_date: str):
    # target_date format: YYYY-MM-DD
    conn = sqlite3.connect("restaurant_sales.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT item_name, quantity, amount, order_time, order_date, payment_mode, order_type 
        FROM orders WHERE order_date = ?
    """, (target_date,))
    rows = cursor.fetchall()
    conn.close()
    
    items_summary = []
    total_collected = 0.0
    
    for row in rows:
        total_collected += row[2]
        items_summary.append({
            "item_name": row[0],
            "quantity": row[1],
            "amount": row[2],
            "time": row[3],
            "date": row[4],
            "payment_mode": row[5],
            "order_type": row[6]
        })
        
    return {
        "date": target_date,
        "total_collected": total_collected,
        "orders": items_summary
    }