# 快速開始指南 (Quick Start Guide)

## 5 分鐘快速上手

本指南將幫助您在 5 分鐘內快速部署 AI 客服系統。

## 前置需求

- Python 3.11+
- Node.js 14+ (若使用 React 前端)
- PostgreSQL 或 MySQL (可選，初期可使用內存資料庫)

## 第 1 步：安裝依賴

```bash
# 安裝 Python 依賴
pip install fastapi uvicorn pydantic python-multipart

# 若使用 Manus 代理人，還需安裝
pip install openai
```

## 第 2 步：啟動後端 API

```bash
# 複製後端程式碼
cp templates/backend_complete.py app.py

# 啟動 FastAPI 伺服器
python app.py

# 伺服器將在 http://localhost:8000 啟動
```

## 第 3 步：測試 API

使用 cURL 或 Postman 測試 API：

```bash
# 1. 註冊客戶
curl -X POST http://localhost:8000/api/v1/customer/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "0123456789"
  }'

# 回應範例：
# {
#   "id": "550e8400-e29b-41d4-a716-446655440000",
#   "name": "John Doe",
#   "email": "john@example.com",
#   "phone": "0123456789",
#   "created_at": "2024-01-01T00:00:00"
# }

# 2. 建立對話
curl -X POST http://localhost:8000/api/v1/chat/conversation \
  -d "customer_id=550e8400-e29b-41d4-a716-446655440000"

# 回應範例：
# {
#   "conversation_id": "660e8400-e29b-41d4-a716-446655440001"
# }

# 3. 發送訊息
curl -X POST "http://localhost:8000/api/v1/chat/message?conv_id=660e8400-e29b-41d4-a716-446655440001" \
  -H "Content-Type: application/json" \
  -d '{
    "sender_type": "customer",
    "content": "Hello, I need help with my order"
  }'

# 4. 獲取對話歷史
curl http://localhost:8000/api/v1/chat/history/660e8400-e29b-41d4-a716-446655440001
```

## 第 4 步：集成前端組件

### 使用 HTML/TailwindCSS 版本

```html
<!-- 在您的 HTML 檔案中引入 -->
<script src="https://cdn.tailwindcss.com"></script>

<!-- 複製 frontend_widget.html 的內容 -->
<div id="chat-widget-button" class="fixed bottom-6 right-6 ...">
  <!-- 聊天按鈕 -->
</div>

<!-- 修改 API 地址 -->
<script>
  const API_BASE_URL = 'http://localhost:8000';
  // ... 其他 JavaScript 代碼
</script>
```

### 使用 React 版本

```jsx
import React from 'react';
import CustomerServiceWidget from './CustomerServiceWidget';

function App() {
  return (
    <div>
      <h1>My App</h1>
      <CustomerServiceWidget 
        apiBaseUrl="http://localhost:8000"
        customerId="550e8400-e29b-41d4-a716-446655440000"
        theme="light"
      />
    </div>
  );
}

export default App;
```

## 第 5 步：配置代理人（可選）

### 使用 Manus AI

在 `backend_complete.py` 中修改代理人調用邏輯：

```python
# 在 send_message 函數中添加
from openai import OpenAI

manus_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

async def get_agent_response(message_content: str, context: dict) -> str:
    response = manus_client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "You are a helpful customer service agent."},
            {"role": "user", "content": message_content}
        ]
    )
    return response.choices[0].message.content
```

## 常見問題

### Q1: 如何連接真實資料庫？

修改 `backend_complete.py`，將內存資料庫替換為 SQLAlchemy ORM：

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://user:password@localhost/customer_service"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# 使用 SessionLocal() 進行資料庫操作
```

### Q2: 如何處理 CORS 錯誤？

CORS 已在 `backend_complete.py` 中配置。若仍有問題，檢查：

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生產環境應指定具體域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Q3: 如何部署至生產環境？

1. 使用 Gunicorn 或 Uvicorn 作為 WSGI/ASGI 伺服器
2. 配置 Nginx 反向代理
3. 使用 Docker 容器化部署
4. 配置 SSL/TLS 憑證

範例 Docker 部署：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 下一步

- 閱讀 `architecture.md` 了解系統設計
- 閱讀 `agent_integration.md` 了解代理人集成
- 查看 `templates/` 中的完整程式碼範例
- 根據需要自定義與擴展系統

## 支援

若遇到問題，請：

1. 檢查 API 伺服器是否正常運行 (`curl http://localhost:8000/health`)
2. 查看伺服器日誌了解錯誤詳情
3. 參考 `agent_integration.md` 進行代理人配置
4. 在 GitHub 上提交 Issue

## 許可證

本技能包採用開源許可證，可自由使用與修改。
