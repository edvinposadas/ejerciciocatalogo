# backend/app/categorias/routes.py
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
from app.db.base import SessionLocal
from app.models.categoria_model import Categoria
from flask_jwt_extended import jwt_required

categoria_bp = Blueprint("categorias", __name__, url_prefix="/api/categorias")

# -----------------------------
# Listar con búsqueda y paginación
# ?search=...&page=1&per_page=10
# -----------------------------
@categoria_bp.get("/")
@jwt_required()
def list_categorias():
    db = SessionLocal()
    try:
        search = (request.args.get("search") or "").strip()
        try:
            page = max(1, int(request.args.get("page", 1)))
            per_page = max(1, min(100, int(request.args.get("per_page", 10))))
        except ValueError:
            return jsonify({"error": "Parámetros de paginación inválidos"}), 400

        query = db.query(Categoria)
        if search:
            query = query.filter(Categoria.nombre.ilike(f"%{search}%"))

        total = query.count()
        rows = (query
                .order_by(Categoria.id.desc())
                .offset((page - 1) * per_page)
                .limit(per_page)
                .all())

        data = [{"id": r.id, "nombre": r.nombre, "descripcion": r.descripcion} for r in rows]

        return jsonify({
            "total": total,
            "page": page,
            "per_page": per_page,
            "data": data
        }), 200
    finally:
        db.close()

# -----------------------------
# Crear
# -----------------------------
@categoria_bp.post("/")
@jwt_required()
def create_categoria():
    data = request.get_json(silent=True) or {}
    nombre = (data.get("nombre") or "").strip()
    descripcion = data.get("descripcion")

    if not nombre:
        return jsonify({"error": "nombre es requerido"}), 400

    db = SessionLocal()
    try:
        cat = Categoria(nombre=nombre, descripcion=descripcion)
        db.add(cat)
        db.commit()
        db.refresh(cat)
        return jsonify({"message": "ok", "id": cat.id}), 201
    except IntegrityError:
        db.rollback()
        return jsonify({"error": "La categoría ya existe"}), 400
    finally:
        db.close()

# -----------------------------
# Obtener por ID
# -----------------------------
@categoria_bp.get("/<int:id>")
@jwt_required()
def get_categoria(id: int):
    db = SessionLocal()
    try:
        cat = db.get(Categoria, id)
        if not cat:
            return jsonify({"error": "Categoría no encontrada"}), 404
        return jsonify({"id": cat.id, "nombre": cat.nombre, "descripcion": cat.descripcion}), 200
    finally:
        db.close()

# -----------------------------
# Actualizar
# -----------------------------
@categoria_bp.put("/<int:id>")
@jwt_required()
def update_categoria(id: int):
    data = request.get_json(silent=True) or {}
    db = SessionLocal()
    try:
        cat = db.get(Categoria, id)
        if not cat:
            return jsonify({"error": "Categoría no encontrada"}), 404

        nuevo_nombre = data.get("nombre", cat.nombre)
        nueva_desc = data.get("descripcion", cat.descripcion)

        if nuevo_nombre is not None:
            nuevo_nombre = nuevo_nombre.strip()
            if not nuevo_nombre:
                return jsonify({"error": "nombre no puede estar vacío"}), 400

            # si cambia el nombre, validar unicidad
            if nuevo_nombre != cat.nombre:
                exists = db.query(Categoria).filter(Categoria.nombre == nuevo_nombre).first()
                if exists:
                    return jsonify({"error": "La categoría ya existe"}), 400
            cat.nombre = nuevo_nombre

        if nueva_desc is not None:
            cat.descripcion = nueva_desc

        db.commit()
        db.refresh(cat)
        return jsonify({"message": "Categoría actualizada", "id": cat.id}), 200

    except IntegrityError:
        db.rollback()
        return jsonify({"error": "No se pudo actualizar la categoría"}), 400
    finally:
        db.close()

# -----------------------------
# Eliminar
# -----------------------------
@categoria_bp.delete("/<int:id>")
@jwt_required()
def delete_categoria(id: int):
    db = SessionLocal()
    try:
        cat = db.get(Categoria, id)
        if not cat:
            return jsonify({"error": "Categoría no encontrada"}), 404

        db.delete(cat)
        db.commit()
        return jsonify({"message": "Categoría eliminada"}), 200
    finally:
        db.close()
