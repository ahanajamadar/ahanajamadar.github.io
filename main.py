from fastapi import FastAPI, WebSocket, HTTPException
from pydantic import BaseModel
import sqlite3
import os
from datetime import datetime

app = FastAPI(title="Anonymous Spy Network")

# Database setup
DB_PATH = "network_data.db"

def init_db():
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender TEXT,
                message TEXT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

init_db()

class Message(BaseModel):
    sender: str
    message: str

@app.get("/")
def read_root():
    return {"status": "active", "network": "anonymous"}

@app.post("/send")
def send_message(msg: Message):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO messages (sender, message) VALUES (?, ?)", (msg.sender, msg.message))
    conn.commit()
    conn.close()
    return {"status": "received", "sender": msg.sender}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # You can process real-time data here
            await websocket.send_text(f"Echo: {data}")
    except Exception as e:
        print(f"Connection closed: {e}")
