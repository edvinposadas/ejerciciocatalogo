# backend/app/presentaciones/routes.py
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func
from app.db.base import SessionLocal
from app.models.presentacion_model import Presentacion
from flask_jwt_extended import jwt_required

presentacion_bp = Blueprint("presentaciones", __name__, url_prefix="/api/presentaciones")

# -----------------------------
# Crear
# -----------------------------
@presentacion_bp.post("/")
@jwt_required()
def create_presentacion():
    db = SessionLocal()
    data = request.get_json(silent=True) or {}
    try:
        nombre = (data.get("nombre") or "").strip()
        descripcion = data.get("descripcion")

        if not nombre:
            return jsonify({"error": "nombre es requerido"}), 400

        obj = Presentacion(nombre=nombre, descripcion=descripcion)
        db.add(obj)
        db.commit()
        db.refresh(obj)

        return jsonify({
            "message": "Presentación creada",
            "data": {"id": obj.id, "nombre": obj.nombre, "descripcion": obj.descripcion}
        }), 201

    except IntegrityError:
        db.rollback()
        return jsonify({"error": "El nombre de la presentación ya existe"}), 400
    finally:
        db.close()

# -----------------------------
# Listar (con búsqueda y paginación)
# ?search=...&page=1&per_page=10
# -----------------------------
@presentacion_bp.get("/")
@jwt_required()
def list_presentaciones():
    db = SessionLocal()
    try:
        search = (request.args.get("search") or "").strip()
        try:
            page = max(1, int(request.args.get("page", 1)))
            per_page = max(1, min(100, int(request.args.get("per_page", 10))))
        except ValueError:
            return jsonify({"error": "Parámetros de paginación inválidos"}), 400

        query = db.query(Presentacion)
        if search:
            # ilike para búsqueda case-insensitive en Postgres
            query = query.filter(Presentacion.nombre.ilike(f"%{search}%"))

        total = query.count()
        rows = query.order_by(Presentacion.id.desc()) \
                    .offset((page - 1) * per_page) \
                    .limit(per_page).all()

        return jsonify({
            "total": total,
            "page": page,
            "per_page": per_page,
            "data": [
                {"id": r.id, "nombre": r.nombre, "descripcion": r.descripcion} for r in rows
            ]
        }), 200

    finally:
        db.close()

# -----------------------------
# Obtener por ID
# -----------------------------
@presentacion_bp.get("/<int:id>")
@jwt_required()
def get_presentacion(id: int):
    db = SessionLocal()
    try:
        obj = db.get(Presentacion, id)
        if not obj:
            return jsonify({"error": "Presentación no encontrada"}), 404
        return jsonify({"id": obj.id, "nombre": obj.nombre, "descripcion": obj.descripcion}), 200
    finally:
        db.close()

# -----------------------------
# Actualizar
# -----------------------------
@presentacion_bp.put("/<int:id>")
@jwt_required()
def update_presentacion(id: int):
    db = SessionLocal()
    data = request.get_json(silent=True) or {}
    try:
        obj = db.get(Presentacion, id)
        if not obj:
            return jsonify({"error": "Presentación no encontrada"}), 404

        nuevo_nombre = data.get("nombre")
        nueva_desc = data.get("descripcion")

        if nuevo_nombre is not None:
            nuevo_nombre = nuevo_nombre.strip()
            if not nuevo_nombre:
                return jsonify({"error": "nombre no puede estar vacío"}), 400
            obj.nombre = nuevo_nombre

        if nueva_desc is not None:
            obj.descripcion = nueva_desc

        db.commit()
        db.refresh(obj)
        return jsonify({
            "message": "Presentación actualizada",
            "data": {"id": obj.id, "nombre": obj.nombre, "descripcion": obj.descripcion}
        }), 200

    except IntegrityError:
        db.rollback()
        return jsonify({"error": "El nombre ya existe"}), 400
    finally:
        db.close()

# -----------------------------
# Eliminar
# -----------------------------
@presentacion_bp.delete("/<int:id>")
@jwt_required()
def delete_presentacion(id: int):
    db = SessionLocal()
    try:
        obj = db.get(Presentacion, id)
        if not obj:
            return jsonify({"error": "Presentación no encontrada"}), 404

        db.delete(obj)
        db.commit()
        return jsonify({"message": "Presentación eliminada"}), 200
    finally:
        db.close()
