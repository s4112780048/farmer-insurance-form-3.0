import os
import json
from datetime import datetime
from io import BytesIO
import requests

from flask import Flask, render_template, request, send_file, abort, redirect, url_for, session

"""
Flask 核心元件

Flask：建立網站

render_template：回傳 HTML（Jinja2）

request：拿使用者送來的表單資料

send_file：讓使用者下載檔案（Excel）

abort：主動丟錯誤（404）
"""

import pandas as pd

from dotenv import load_dotenv
import os

load_dotenv()


import google_access_token


"""
1. 目前需要改的點 要把file_path不要是在這邊存取 要把它改到其他地方存取，這樣才不會有權限問題，因為在heroku上面是沒有辦法直接寫入檔案的，所以我們需要把它改成寫入到一個資料庫或者是雲端儲存服務上面，這樣就可以避免權限問題了。

"""

import storage.planetscale as planetscale

# 專案路徑設定
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Flask app 初始化，指定 templates 和 static 資料夾位置
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)

app.secret_key = os.getenv("SECRET_KEY")

CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")

# 首頁路由，顯示歡迎頁面
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/apply")
def apply():
    return render_template("apply.html")

@app.route("/success")
def success():
    return render_template("success.html")

@app.route("/success_login")
def success_login():

    user = session.get("user")

    if not user:
        return redirect("/login")

    conn = planetscale.get_conn()
    cur = conn.cursor(dictionary=True)

    cur.execute(
        """
        SELECT *
        FROM insurance_applications
        WHERE user_id = %s
        ORDER BY created_at DESC
        """,
        (user["id"],)
    )

    records = cur.fetchall()

    # 先寫死測試
    token_balance = 125.50
    token_rate = 3.20
    cash_value = round(token_balance * token_rate, 2)

    cur.close()
    conn.close()

    return render_template(
        "success_login_page.html",
        user=user,
        records=records,
        token_balance=token_balance,
        token_rate=token_rate,
        cash_value=cash_value
    )

@app.route("/login")
def login():

    # if "user" not in session:
    #     return redirect("/login")
    
    return render_template("login.html")

@app.route("/login/google")
def login_google():

    google_auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        "?client_id=" + CLIENT_ID +
        "&redirect_uri=http://127.0.0.1:3000/google/callback"
        "&response_type=code"
        "&scope=openid%20email%20profile"
    )

    return redirect(google_auth_url)

@app.route("/google/callback")
def google_callback():

    code = request.args.get("code")

    if not code:
        return redirect("/login")

    access_token = google_access_token.get_access_token(code)

    user_res = requests.get(
        "https://www.googleapis.com/oauth2/v2/userinfo",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    user_data = user_res.json()

    user_id = user_data["id"]
    email = user_data["email"]
    name = user_data["name"]
    picture = user_data.get("picture")

    conn = planetscale.get_conn()
    cur = conn.cursor(dictionary=True)

    cur.execute(
        "SELECT * FROM users WHERE id = %s",
        (user_id,)
    )

    user = cur.fetchone()

    if not user:

        cur.execute(
            """
            INSERT INTO users (id, email, name , picture)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, email, name, picture)
        )

        conn.commit()

    cur.close()
    conn.close()

    session["user"] = {
        "id": user_id,
        "email": email,
        "name": name,
        "picture": picture
    }

    return redirect(url_for("success_login"))

@app.route("/logout")
def logout():

    session.clear()   # 清空登入資訊

    return redirect(url_for("index"))

@app.route("/checkout", methods=["POST"])
def checkout():
    form_data = request.form.to_dict()

    # 先把申請資料暫存在 session，付款後再正式處理
    session["application_form"] = form_data

    fee = 200

    return render_template("checkout.html", fee=fee, form_data=form_data)


@app.route("/pay", methods=["POST"])
def pay():
    form_data = session.get("application_form")

    if not form_data:
        return redirect(url_for("apply"))

    # 這裡之後可以接真正的資料庫寫入 / 金流
    # 目前先模擬付款成功後直接完成申請

    session.pop("application_form", None)

    return redirect(url_for("success"))

"""
Google OAuth 2.0 登入回傳東東：
{
 "id": "109283019283019283",
 "email": "user@gmail.com",
 "verified_email": true,
 "name": "Chi Yu",
 "given_name": "Chi",
 "family_name": "Yu",
 "picture": "https://....",
 "locale": "en"
}
"""


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=port)
