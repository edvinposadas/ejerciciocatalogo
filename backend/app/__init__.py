# backend/app/__init__.py
import os
from datetime import timedelta
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from app.db.base import init_db

# Importar blueprints
from app.auth.routes import auth_bp
from app.productos.routes import producto_bp
from app.categorias.routes import categoria_bp
from app.presentaciones.routes import presentacion_bp
from app.blueprints.health_bp import health_bp


def create_app():
    app = Flask(__name__)

    # --- Configuración JWT ---
    app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "super-secreto")  
    app.config["JWT_TOKEN_LOCATION"] = ["headers", "cookies"]
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=30)   # Access token = 30 min
    app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=7)      # Refresh token = 7 días
    app.config["JWT_COOKIE_SECURE"] = False       # True en producción con HTTPS
    app.config["JWT_COOKIE_SAMESITE"] = "Lax"
    app.config["JWT_COOKIE_CSRF_PROTECT"] = False # luego podemos activarlo
    app.config["JWT_SESSION_COOKIE"] = True  # Cookies de sesión (se borran al cerrar navegador)

    # Inicializamos JWT
    JWTManager(app)

    # Inicializamos DB
    init_db()

    # CORS para /api/*
    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

    # Registramos blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(categoria_bp)
    app.register_blueprint(presentacion_bp)
    app.register_blueprint(producto_bp) 

    return app
