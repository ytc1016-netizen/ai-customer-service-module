# AI 客服系統架構設計 (AI Customer Service Module Architecture)

## 1. 系統概述
本模組旨在提供一個可商用、開源且易於集成的 AI 客服解決方案。它採用模組化設計，支援 API 對接，並預留了代理人（Agent）統一回覆的機制。

## 2. 功能模組

本 AI 客服系統模組包含以下核心功能模組，旨在提供全面的客戶服務與管理能力：

| 模組名稱             | 英文名稱               | 功能描述                                                              |
| :------------------- | :--------------------- | :-------------------------------------------------------------------- |
| **對話管理**         | Chat Management        | 處理客戶與 AI 之間的即時訊息交換，確保溝通順暢。                      |
| **客戶資料庫**       | Customer CRM           | 儲存客戶基本資訊、標籤、偏好與對話歷史，以提供個人化服務。            |
| **知識庫**           | Knowledge Base         | 儲存產品手冊、常見問題 (FAQ) 等資訊，供 AI 代理人快速檢索與回覆。     |
| **代理人路由**       | Agent Routing          | 根據問題類型自動分配至特定的 AI 代理人或人工客服（預留），提高處理效率。|
| **SEO 與分析**       | SEO & Analytics        | 提供對話趨勢分析，並支援搜尋引擎優化（如 FAQ 結構化數據），提升可見度。|

## 3. 資料表設計 (Database Schema)
### `customers` 表

| 欄位名稱     | 資料類型     | 說明                                 |
| :----------- | :----------- | :----------------------------------- |
| `id`         | UUID         | 主鍵，客戶唯一識別碼                 |
| `name`       | String       | 客戶姓名                             |
| `email`      | String       | 客戶電子郵件，必須唯一               |
| `phone`      | String       | 客戶電話號碼                         |
| `metadata`   | JSONB        | 儲存客戶的額外屬性或自定義資料       |
| `created_at` | Timestamp    | 客戶資料建立時間                     |

### `conversations` 表

| 欄位名稱      | 資料類型     | 說明                                 |
| :------------ | :----------- | :----------------------------------- |
| `id`          | UUID         | 主鍵，對話唯一識別碼                 |
| `customer_id` | UUID         | 外鍵，關聯至 `customers` 表的 `id`   |
| `status`      | Enum         | 對話狀態 (open, closed, pending)     |
| `agent_id`    | String       | 處理此對話的代理人 ID                |
| `created_at`  | Timestamp    | 對話建立時間                         |

### `messages` 表

| 欄位名稱          | 資料類型     | 說明                                 |
| :---------------- | :----------- | :----------------------------------- |
| `id`              | UUID         | 主鍵，訊息唯一識別碼                 |
| `conversation_id` | UUID         | 外鍵，關聯至 `conversations` 表的 `id` |
| `sender_type`     | Enum         | 訊息發送者類型 (customer, agent, system) |
| `content`         | Text         | 訊息內容                             |
| `timestamp`       | Timestamp    | 訊息發送時間                         |

## 4. API 端點 (Endpoints)

本模組提供以下標準化 API 端點，方便外部系統進行集成與互動：

| 方法   | 路徑                       | 說明                 |
| :----- | :------------------------- | :------------------- |
| `POST` | `/api/v1/chat/message`     | 發送訊息至客服系統   |
| `GET`  | `/api/v1/chat/history/{conv_id}` | 獲取指定對話的歷史記錄 |
| `POST` | `/api/v1/customer/register`| 註冊新客戶並初始化資料 |
| `GET`  | `/api/v1/knowledge/search` | 檢索知識庫（預留）   |

## 5. 代理人集成機制
- 支援透過 Webhook 或直接 API 調用將對話轉發給 Manus 或其他自定義代理人。
- 提供 `agent_context` 注入，確保代理人具備客戶背景資訊。
