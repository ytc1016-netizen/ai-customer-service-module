# 代理人集成指南 (Agent Integration Guide)

## 概述

本文件說明如何將 AI 客服系統與代理人（如 Manus AI）進行集成，以實現自動化的客戶回覆機制。

## 代理人回覆流程

### 1. 訊息流向

```
客戶訊息 → API (/api/v1/chat/message) → 後端處理 → 代理人觸發 → AI 回覆 → 存儲至資料庫 → 前端顯示
```

### 2. 代理人上下文 (Agent Context)

當後端收到客戶訊息時，應將以下資訊傳遞給代理人：

```json
{
  "conversation_id": "uuid",
  "customer_id": "uuid",
  "customer_info": {
    "name": "客戶姓名",
    "email": "customer@example.com",
    "phone": "電話號碼",
    "metadata": {}
  },
  "message_history": [
    {
      "sender_type": "customer",
      "content": "訊息內容",
      "timestamp": "2024-01-01T00:00:00Z"
    }
  ],
  "knowledge_base": [
    {
      "question": "常見問題",
      "answer": "回答內容"
    }
  ]
}
```

## 集成方式

### 方式 1：Webhook 回調

後端在收到訊息後，透過 HTTP POST 請求將訊息與上下文發送給代理人服務。

**實現步驟：**

1. 在 `backend_complete.py` 中修改 `send_message` 函數：

```python
async def send_message(conv_id: str, message: MessageCreate):
    # ... 現有邏輯 ...
    
    # 觸發代理人回覆
    agent_context = await prepare_agent_context(conv_id, message.content)
    await call_agent_webhook(agent_context)
    
    return {"message_id": msg_id, "status": "success"}

async def prepare_agent_context(conv_id: str, user_message: str):
    """準備代理人上下文"""
    conv = db["conversations"][conv_id]
    customer = db["customers"][conv["customer_id"]]
    messages = db["messages"].get(conv_id, [])[-10:]  # 最近 10 條訊息
    
    return {
        "conversation_id": conv_id,
        "customer_id": conv["customer_id"],
        "customer_info": customer,
        "user_message": user_message,
        "message_history": messages,
        "knowledge_base": list(db["knowledge_base"].values())
    }

async def call_agent_webhook(context: dict):
    """調用代理人 Webhook"""
    webhook_url = "https://your-agent-service.com/webhook"
    try:
        response = await axios.post(webhook_url, context)
        return response.data
    except Exception as e:
        print(f"Agent webhook failed: {e}")
```

### 方式 2：直接 API 調用

後端直接調用代理人的 API 端點，等待回覆後再儲存至資料庫。

```python
async def call_agent_api(context: dict) -> str:
    """直接調用代理人 API"""
    agent_api_url = "https://your-agent-service.com/api/v1/chat/response"
    try:
        response = await axios.post(agent_api_url, context)
        agent_response = response.data.get("response")
        
        # 儲存代理人回覆
        msg_id = str(uuid.uuid4())
        agent_msg = {
            "id": msg_id,
            "conversation_id": context["conversation_id"],
            "sender_type": "agent",
            "content": agent_response,
            "timestamp": datetime.now()
        }
        db["messages"][context["conversation_id"]].append(agent_msg)
        
        return agent_response
    except Exception as e:
        print(f"Agent API call failed: {e}")
        return "抱歉，我暫時無法回覆您的訊息。"
```

## Manus 代理人集成

若使用 Manus AI 作為代理人，可透過以下方式集成：

### 1. 配置 Manus API

在 `backend_complete.py` 中添加 Manus 集成：

```python
import os
from openai import OpenAI

# 初始化 Manus 客戶端
manus_client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://api.manus.im/v1"  # Manus API 端點
)

async def call_manus_agent(context: dict) -> str:
    """調用 Manus AI 代理人"""
    try:
        # 準備提示詞
        system_prompt = f"""
        您是一位專業的客服代理人。
        客戶信息：{context['customer_info']['name']}
        對話歷史：{json.dumps(context['message_history'])}
        知識庫：{json.dumps(context['knowledge_base'])}
        
        請根據上述信息，為客戶提供有幫助的回覆。
        """
        
        response = manus_client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": context["user_message"]}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        return response.choices[0].message.content
    except Exception as e:
        print(f"Manus API call failed: {e}")
        return "抱歉，我暫時無法回覆您的訊息。"
```

### 2. 環境變數設定

確保設定以下環境變數：

```bash
export OPENAI_API_KEY="your-manus-api-key"
export AGENT_TYPE="manus"  # 指定使用 Manus 代理人
```

## 代理人路由

若系統中有多個代理人，可根據問題類型進行路由：

```python
async def route_to_agent(conv_id: str, message_content: str) -> str:
    """根據訊息內容路由至適當的代理人"""
    
    # 分類訊息
    if "訂單" in message_content or "發票" in message_content:
        agent_type = "order_agent"
    elif "技術" in message_content or "問題" in message_content:
        agent_type = "tech_agent"
    else:
        agent_type = "general_agent"
    
    # 獲取代理人配置
    agent_config = db["agent_config"].get(agent_type)
    
    if agent_config["agent_type"] == "manus":
        return await call_manus_agent(context)
    elif agent_config["agent_type"] == "human":
        # 轉接至人工客服
        return "正在為您轉接至人工客服..."
    else:
        return "無法路由至適當的代理人"
```

## 測試代理人集成

### 使用 cURL 測試

```bash
# 1. 註冊客戶
curl -X POST http://localhost:8000/api/v1/customer/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Test User","email":"test@example.com","phone":"0123456789"}'

# 2. 建立對話
curl -X POST http://localhost:8000/api/v1/chat/conversation \
  -d "customer_id=<customer_id>"

# 3. 發送訊息
curl -X POST "http://localhost:8000/api/v1/chat/message?conv_id=<conv_id>" \
  -H "Content-Type: application/json" \
  -d '{"sender_type":"customer","content":"您好，我想詢問訂單狀態"}'

# 4. 獲取對話歷史
curl http://localhost:8000/api/v1/chat/history/<conv_id>
```

## 最佳實踐

1. **錯誤處理**: 若代理人無法回覆，應返回預設訊息並記錄錯誤日誌。
2. **超時設定**: 為代理人 API 調用設定合理的超時時間（建議 5-10 秒）。
3. **上下文限制**: 避免傳遞過多的對話歷史，建議限制在最近 10-20 條訊息。
4. **日誌記錄**: 記錄所有代理人調用，以便後續分析與改進。
5. **監控與告警**: 監控代理人回覆率與平均回覆時間，設定告警機制。
