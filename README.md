# FarmGuard 2.0

FarmGuard 是一個農業保險申請 Demo，前端與頁面渲染由 Flask 提供，投保資料 API 由 FastAPI 提供，資料儲存在 PlanetScale MySQL。

## 架構說明
- Flask (`app.py`): 頁面路由、Google OAuth 登入、Session 管理。
- FastAPI (`storage/planetscale.py`): 投保資料 CRUD API。
- MySQL (PlanetScale): `users`、`insurance_applications` 資料表。
- 前端 (`templates/` + `static/`): 表單、登入頁、投保紀錄頁、MetaMask 連線按鈕。

## 主要流程
1. 使用者進入 `/login`，點擊 Google 登入。
2. Flask 完成 OAuth callback 後，建立/更新 `session["user"]`，導向 `/success_login`。
3. `success_login_page.html` 把 `user_id` 寫進瀏覽器 `localStorage`。
4. 使用者到 `/apply` 填表，前端 JS 對 `http://127.0.0.1:8000/applications` 送出 POST。
5. FastAPI 寫入 MySQL，前端導回 `/success_login` 顯示最新紀錄。

## 目錄
```text
.
├── app.py                      # Flask server (port 3000)
├── google_access_token.py      # Google code -> access token
├── storage/
│   ├── planetscale.py          # FastAPI server (port 8000)
│   └── model.py                # SQLAlchemy model (目前未接入主流程)
├── templates/                  # Jinja2 templates
├── static/                     # CSS / JS / images
├── requirements.txt
└── README.md
```

## 環境需求
- Python 3.10+
- MySQL 資料庫（建議 PlanetScale）
- Google OAuth Client（Web application）
- 選配: MetaMask（前端可連接錢包地址）

## 環境變數
在專案根目錄建立 `.env`:

```env
SECRET_KEY=your_flask_secret
CLIENT_ID=your_google_client_id
CLIENT_SECRET=your_google_client_secret

DATABASE_HOST=your_db_host
DATABASE_USERNAME=your_db_user
DATABASE_PASSWORD=your_db_password
DATABASE_NAME=your_db_name
```

## 安裝
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 若 requirements 安裝失敗，可手動補齊
pip install flask flask-sqlalchemy pymysql mysql-connector-python python-dotenv requests fastapi uvicorn
```

## 啟動方式
需要開兩個服務:

1. 啟動 FastAPI（資料 API，8000）
```bash
source venv/bin/activate
uvicorn storage.planetscale:app --reload --host 127.0.0.1 --port 8000
```

2. 啟動 Flask（網頁，3000）
```bash
source venv/bin/activate
python app.py
```

開啟 `http://127.0.0.1:3000`

## 路由一覽
Flask:
- `GET /` 首頁
- `GET /login` 登入頁
- `GET /login/google` 導向 Google OAuth
- `GET /google/callback` OAuth callback
- `GET /success_login` 會員投保紀錄頁
- `GET /apply` 投保表單頁
- `GET /success` 成功頁
- `GET /logout` 登出

FastAPI:
- `GET /applications` 取得所有投保資料
- `POST /applications` 建立投保資料
- `GET /applications/{app_id}` 取得單筆
- `DELETE /applications/{app_id}` 刪除單筆

## 注意事項
- 前端 `static/js/script.js` 將 API URL 寫死為 `http://127.0.0.1:8000`，部署前需改成你的 API 網域。
- `login/google` 與 token 交換的 redirect URI 目前固定為 `http://127.0.0.1:3000/google/callback`，需與 Google Console 設定完全一致。
- `storage/model.py` 目前未實際接入執行流程，主資料存取由 `storage/planetscale.py` 的 MySQL SQL 寫法處理。

## 後續可改進
- 把 API URL 改成環境變數，避免寫死。
- 為 FastAPI 增加身份驗證（目前只靠 `user_id` 欄位判斷）。
- 將 Flask 與 FastAPI 整合成單一服務或使用 reverse proxy 管理。
