# backend/app/auth/routes.py
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
from app.models.user_model import User
from app.db.base import SessionLocal
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    set_refresh_cookies,
    unset_jwt_cookies,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# -----------------------------
# Registro
# -----------------------------
@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "username y password son requeridos"}), 400

    db = SessionLocal()
    try:
        if db.query(User).filter(User.username == username).first():
            return jsonify({"error": "El usuario ya existe"}), 409

        user = User(username=username)
        user.set_password(password)  # guarda hash en columna 'password' o 'password_hash' según tu modelo
        db.add(user)
        db.commit()
        db.refresh(user)

        return jsonify({
            "message": "Usuario registrado exitosamente",
            "user": {"id": user.id, "username": user.username}
        }), 201

    except IntegrityError:
        db.rollback()
        return jsonify({"error": "Error al crear el usuario"}), 400
    finally:
        db.close()

# -----------------------------
# Login (devuelve access en JSON y refresh en cookie HTTPOnly)
# -----------------------------
@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "username y password son requeridos"}), 400

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == username).first()
        if not user or not user.check_password(password):
            return jsonify({"error": "Usuario o contraseña incorrecta"}), 401

        access_token = create_access_token(identity=str(user.id),
            additional_claims={"username": user.username}
        )
        refresh_token = create_refresh_token(identity=str(user.id))

        resp = jsonify({
            "message": f"Bienvenido {user.username}",
            "access_token": access_token,
            "user": {"id": user.id, "username": user.username}
        })
        # refresh en cookie HTTPOnly
        set_refresh_cookies(resp, refresh_token)
        return resp, 200
    finally:
        db.close()

# -----------------------------
# Refresh (usa cookie de refresh)
# -----------------------------
@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    user_id = get_jwt_identity()
    new_access = create_access_token(identity=str(user_id))
    return jsonify({"access_token": new_access}), 200

# -----------------------------
# Usuario actual (requiere access token)
# -----------------------------
@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = get_jwt_identity()
    db = SessionLocal()
    try:
        # Si usas SQLAlchemy 1.4/2.0, .get es correcto en Session
        user = db.get(User, int(user_id))
        if not user:
            return jsonify({"error": "Usuario no encontrado"}), 404
        return jsonify({"id": user.id, "username": user.username}), 200
    finally:
        db.close()

# -----------------------------
# Logout (borra cookies de JWT)
# -----------------------------
@auth_bp.post("/logout")
def logout():
    resp = jsonify({"message": "Sesión cerrada"})
    unset_jwt_cookies(resp)
    return resp, 200
