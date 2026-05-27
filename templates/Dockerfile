# AI 客服系統 - Docker 部署範例

FROM python:3.11-slim

# 設定工作目錄
WORKDIR /app

# 安裝系統依賴
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 複製 requirements.txt
COPY requirements.txt .

# 安裝 Python 依賴
RUN pip install --no-cache-dir -r requirements.txt

# 複製應用程式
COPY backend_complete.py app.py

# 暴露埠口
EXPOSE 8000

# 啟動應用
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
