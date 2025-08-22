from sqlalchemy import Column, Integer, String
from sqlalchemy.sql import quoted_name
from app.db.base import Base
from werkzeug.security import generate_password_hash, check_password_hash

class User(Base):
    # Forzar comillas para el identificador reservado "user" en PostgreSQL
    __tablename__ = quoted_name("user", True)

    # Ajusta si tu PK real se llama distinto:
    id = Column(Integer, primary_key=True, index=True)

    # Deben coincidir con tus columnas reales
    username = Column(String(50), unique=True, nullable=False)
    # Guardaremos aquí el hash (no texto plano)
    password = Column(String(200), nullable=False)

    def set_password(self, raw_password: str):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password, raw_password)
