from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import datetime
import uuid

app = FastAPI(title="AI Customer Service API")

# Models
class Message(BaseModel):
    id: str = str(uuid.uuid4())
    sender_type: str # 'customer', 'agent', 'system'
    content: str
    timestamp: datetime.datetime = datetime.datetime.now()

class Conversation(BaseModel):
    id: str = str(uuid.uuid4())
    customer_id: str
    messages: List[Message] = []
    status: str = "open"

# Mock Database
db = {
    "conversations": {},
    "customers": {}
}

@app.post("/api/v1/chat/message")
async def send_message(conv_id: str, msg: Message):
    """
    發送訊息並觸發 AI 代理人回覆邏輯。
    """
    if conv_id not in db["conversations"]:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    db["conversations"][conv_id].messages.append(msg)
    
    # 這裡預留對接代理人（如 Manus）的邏輯
    # response = await call_ai_agent(msg.content)
    
    return {"status": "success", "message_id": msg.id}

@app.get("/api/v1/chat/history/{conv_id}")
async def get_history(conv_id: str):
    """
    獲取指定對話的歷史記錄。
    """
    if conv_id not in db["conversations"]:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return db["conversations"][conv_id]

@app.post("/api/v1/customer/register")
async def register_customer(name: str, email: str):
    """
    註冊新客戶並初始化資料表。
    """
    cust_id = str(uuid.uuid4())
    db["customers"][cust_id] = {"name": name, "email": email}
    return {"customer_id": cust_id}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
