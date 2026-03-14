from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import mysql.connector
import os
from fastapi import Request, HTTPException
from starlette.middleware.sessions import SessionMiddleware

# 載入 .env
load_dotenv()

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key="super-secret-key"
)
# CORS 設定 (讓前端 localhost 可以呼叫 API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:3000",
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------
# Pydantic Model
# ---------

class InsuranceApplication(BaseModel):
    user_id: str
    name: str
    national_id: str
    phone: str
    location: str
    crop: str
    types: str
    times: str
    account: str
    more_information: str

# ---------
# 資料庫連線
# ---------

def get_conn():
    return mysql.connector.connect(
        host=os.getenv("DATABASE_HOST"),
        user=os.getenv("DATABASE_USERNAME"),
        password=os.getenv("DATABASE_PASSWORD"),
        database=os.getenv("DATABASE_NAME"),
        ssl_disabled=False
    )


# ---------
# GET 取得所有投保資料
# ---------

@app.get("/applications")
def get_applications():

    try:
        conn = get_conn()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT *
            FROM insurance_applications
            ORDER BY id DESC
        """)

        rows = cur.fetchall()

        cur.close()
        conn.close()

        return rows

    except Exception as e:
        return {"error": str(e)}


# ---------
# POST 新增投保資料
# ---------

@app.post("/applications")
def create_application(data: InsuranceApplication):

    # ⭐ 後端再次檢查
    if not data.user_id:
        raise HTTPException(status_code=401, detail="未登入")

    conn = get_conn()
    cur = conn.cursor()

    sql = """
    INSERT INTO insurance_applications
    (user_id, name, national_id, phone, location, crop, types, times, account, more_information)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """

    values = (
        data.user_id,
        data.name,
        data.national_id,
        data.phone,
        data.location,
        data.crop,
        data.types,
        data.times,
        data.account,
        data.more_information
    )

    cur.execute(sql, values)
    conn.commit()

    return {"message": "新增成功"}

# ---------
# GET 單筆資料
# ---------

@app.get("/applications/{app_id}")
def get_application(app_id: int):

    try:
        conn = get_conn()
        cur = conn.cursor(dictionary=True)

        cur.execute(
            "SELECT * FROM insurance_applications WHERE id = %s",
            (app_id,)
        )

        row = cur.fetchone()

        cur.close()
        conn.close()

        if not row:
            return {"message": "找不到資料"}

        return row

    except Exception as e:
        return {"error": str(e)}


# ---------
# DELETE 刪除資料
# ---------

@app.delete("/applications/{app_id}")
def delete_application(app_id: int):

    try:
        conn = get_conn()
        cur = conn.cursor()

        cur.execute(
            "DELETE FROM insurance_applications WHERE id = %s",
            (app_id,)
        )

        conn.commit()

        cur.close()
        conn.close()

        return {"message": "刪除成功"}

    except Exception as e:
        return {"error": str(e)}