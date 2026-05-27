"""
AI 客服系統 - 完整後端實現
支援 FastAPI + PostgreSQL/MySQL
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
import json

# ============ Pydantic Models ============

class CustomerCreate(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class CustomerResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: Optional[str]
    created_at: datetime

class MessageCreate(BaseModel):
    sender_type: str  # 'customer', 'agent', 'system'
    content: str
    metadata: Optional[Dict[str, Any]] = None

class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    sender_type: str
    content: str
    timestamp: datetime

class ConversationResponse(BaseModel):
    id: str
    customer_id: str
    status: str
    agent_id: Optional[str]
    messages: List[MessageResponse]
    created_at: datetime

class KnowledgeBaseItem(BaseModel):
    category: str
    question: str
    answer: str
    tags: Optional[List[str]] = None

# ============ FastAPI App ============

app = FastAPI(
    title="AI Customer Service API",
    description="Professional AI Customer Service System",
    version="1.0.0"
)

# CORS 設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ 模擬資料庫（實際應使用真實資料庫） ============

db = {
    "customers": {},
    "conversations": {},
    "messages": {},
    "knowledge_base": {},
    "agent_config": {}
}

# ============ 客戶管理 API ============

@app.post("/api/v1/customer/register", response_model=CustomerResponse)
async def register_customer(customer: CustomerCreate):
    """
    註冊新客戶
    """
    customer_id = str(uuid.uuid4())
    db["customers"][customer_id] = {
        "id": customer_id,
        "name": customer.name,
        "email": customer.email,
        "phone": customer.phone,
        "metadata": customer.metadata or {},
        "created_at": datetime.now()
    }
    return db["customers"][customer_id]

@app.get("/api/v1/customer/{customer_id}", response_model=CustomerResponse)
async def get_customer(customer_id: str):
    """
    獲取客戶資訊
    """
    if customer_id not in db["customers"]:
        raise HTTPException(status_code=404, detail="Customer not found")
    return db["customers"][customer_id]

@app.post("/api/v1/customer/{customer_id}/profile")
async def update_customer_profile(customer_id: str, customer: CustomerCreate):
    """
    更新客戶資訊
    """
    if customer_id not in db["customers"]:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    db["customers"][customer_id].update({
        "name": customer.name,
        "email": customer.email,
        "phone": customer.phone,
        "metadata": customer.metadata or {}
    })
    return db["customers"][customer_id]

# ============ 對話管理 API ============

@app.post("/api/v1/chat/conversation")
async def create_conversation(customer_id: str):
    """
    建立新對話
    """
    if customer_id not in db["customers"]:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    conv_id = str(uuid.uuid4())
    db["conversations"][conv_id] = {
        "id": conv_id,
        "customer_id": customer_id,
        "status": "open",
        "agent_id": None,
        "created_at": datetime.now()
    }
    return {"conversation_id": conv_id}

@app.post("/api/v1/chat/message")
async def send_message(conv_id: str, message: MessageCreate):
    """
    發送訊息至對話
    """
    if conv_id not in db["conversations"]:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    msg_id = str(uuid.uuid4())
    msg_data = {
        "id": msg_id,
        "conversation_id": conv_id,
        "sender_type": message.sender_type,
        "content": message.content,
        "metadata": message.metadata or {},
        "timestamp": datetime.now()
    }
    
    if conv_id not in db["messages"]:
        db["messages"][conv_id] = []
    
    db["messages"][conv_id].append(msg_data)
    
    # 觸發代理人回覆邏輯（預留）
    # await trigger_agent_response(conv_id, message.content)
    
    return {"message_id": msg_id, "status": "success"}

@app.get("/api/v1/chat/history/{conv_id}")
async def get_conversation_history(conv_id: str, limit: int = Query(50, ge=1, le=100)):
    """
    獲取對話歷史
    """
    if conv_id not in db["conversations"]:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    messages = db["messages"].get(conv_id, [])
    return {
        "conversation_id": conv_id,
        "messages": messages[-limit:],
        "total": len(messages)
    }

@app.get("/api/v1/chat/conversation/{conv_id}")
async def get_conversation(conv_id: str):
    """
    獲取對話詳情
    """
    if conv_id not in db["conversations"]:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    conv = db["conversations"][conv_id]
    messages = db["messages"].get(conv_id, [])
    
    return {
        **conv,
        "messages": messages
    }

@app.put("/api/v1/chat/conversation/{conv_id}/status")
async def update_conversation_status(conv_id: str, status: str):
    """
    更新對話狀態
    """
    if conv_id not in db["conversations"]:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    if status not in ["open", "closed", "pending"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    db["conversations"][conv_id]["status"] = status
    return {"status": "updated"}

# ============ 知識庫 API ============

@app.post("/api/v1/knowledge/add")
async def add_knowledge(item: KnowledgeBaseItem):
    """
    新增知識庫項目
    """
    kb_id = str(uuid.uuid4())
    db["knowledge_base"][kb_id] = {
        "id": kb_id,
        **item.dict(),
        "created_at": datetime.now()
    }
    return {"kb_id": kb_id}

@app.get("/api/v1/knowledge/search")
async def search_knowledge(query: str, category: Optional[str] = None):
    """
    搜尋知識庫
    """
    results = []
    for kb_item in db["knowledge_base"].values():
        if query.lower() in kb_item["question"].lower() or query.lower() in kb_item["answer"].lower():
            if category is None or kb_item["category"] == category:
                results.append(kb_item)
    
    return {"results": results, "total": len(results)}

# ============ 代理人配置 API ============

@app.post("/api/v1/agent/config")
async def set_agent_config(agent_id: str, agent_name: str, agent_type: str, config: Dict[str, Any]):
    """
    配置代理人
    """
    if agent_type not in ["ai", "human", "hybrid"]:
        raise HTTPException(status_code=400, detail="Invalid agent type")
    
    db["agent_config"][agent_id] = {
        "agent_id": agent_id,
        "agent_name": agent_name,
        "agent_type": agent_type,
        "config": config,
        "is_active": True,
        "created_at": datetime.now()
    }
    return {"status": "configured"}

@app.get("/api/v1/agent/{agent_id}")
async def get_agent_config(agent_id: str):
    """
    獲取代理人配置
    """
    if agent_id not in db["agent_config"]:
        raise HTTPException(status_code=404, detail="Agent not found")
    return db["agent_config"][agent_id]

# ============ 健康檢查 ============

@app.get("/health")
async def health_check():
    """
    系統健康檢查
    """
    return {"status": "healthy"}

# ============ 主程式 ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
