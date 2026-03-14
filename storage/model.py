from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# 定義 Application 模型，對應到資料庫中的 applications 表格
class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    id_number = db.Column(db.String(20), nullable=False, unique=True)
    phone = db.Column(db.String(30), nullable=False)
    crop = db.Column(db.String(50), nullable=False)
    area = db.Column(db.Float, nullable=False)
    address = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow) # 紀錄申請的時間
    start_time = db.Column(db.DateTime, nullable=False) # 耕作開始時間
    end_time = db.Column(db.DateTime, nullable=False) # 耕作結束