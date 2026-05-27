---
name: ai-customer-service-module
description: 專業級 AI 客服系統模組。用於：快速在 Web/App 中整合 AI 客服、建立客戶資料表、對接代理人 API、自動化 SEO 常見問題設定。
---

# AI 客服系統模組 (AI Customer Service Module)

本技能包提供了一套完整的、可商用的 AI 客服系統模板。它旨在解決傳統客服系統開發複雜、難以理解的問題，並提供標準化的 API 與前端組件，方便開發者直接對接。

## 核心功能

1. **快速集成**: 提供 HTML/TailwindCSS 前端組件（Widget），可直接嵌入任何網頁。
2. **標準 API**: 基於 FastAPI 的後端架構，包含訊息傳遞、對話歷史與客戶註冊。
3. **資料結構**: 預定義的資料庫 Schema，涵蓋客戶（CRM）、對話（Conversations）與訊息（Messages）。
4. **代理人對接**: 專為代理人（Agent）設計的統一回覆介面，支援 Context 注入。
5. **SEO 優化**: 內建 Schema.org FAQ 結構化數據支援，提升搜尋引擎可見度。

## 資源指南

### 1. 架構說明
請參閱 `references/architecture.md` 了解詳細的系統設計與資料表結構。

### 2. 後端開發
使用 `templates/backend_api.py` 作為您的後端起點。它包含了基本的 CRUD 邏輯與 API 端點定義。

### 3. 前端部署
將 `templates/frontend_widget.html` 的代碼片段複製到您的網站中，即可獲得一個專業的聊天視窗。

## 使用流程

1. **初始化環境**: 確保您的系統已安裝 Python 3.11+ 並安裝依賴：`pip install fastapi uvicorn pydantic`。
2. **配置資料庫**: 根據 `references/architecture.md` 中的 Schema 建立您的資料庫表（建議使用 PostgreSQL 或 MySQL）。
3. **啟動 API**: 運行後端腳本並根據需要修改代理人調用邏輯。
4. **嵌入前端**: 將 HTML 模板整合至您的 App 或網站前端，並將 API 地址指向您的後端服務。

## 代理人回覆機制
當系統收到 `POST /api/v1/chat/message` 請求時，後端應將訊息內容發送給指定的 AI 代理人。代理人應具備以下資訊以提供精準回覆：
- **客戶背景**: 從資料庫檢索的客戶標籤與偏好。
- **對話歷史**: 最近 5-10 條訊息內容。
- **知識庫**: 產品相關的 FAQ 文件。
