# backend/app/productos/routes.py
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
from app.db.base import SessionLocal
from app.models.producto_model import Producto
# Si necesitas los modelos para validaciones adicionales, puedes mantenerlos:
# from app.models.categoria_model import Categoria
# from app.models.presentacion_model import Presentacion
from flask_jwt_extended import jwt_required

producto_bp = Blueprint("productos", __name__, url_prefix="/api/productos")

# -----------------------------
# Listar con búsqueda y paginación
# ?search=...&page=1&per_page=10
# -----------------------------
@producto_bp.get("/")
@jwt_required()
def get_productos():
    db = SessionLocal()
    try:
        search = (request.args.get("search") or "").strip()
        try:
            page = max(1, int(request.args.get("page", 1)))
            per_page = max(1, min(100, int(request.args.get("per_page", 10))))
        except ValueError:
            return jsonify({"error": "Parámetros de paginación inválidos"}), 400

        query = db.query(Producto)
        if search:
            query = query.filter(Producto.nombre.ilike(f"%{search}%"))

        total = query.count()
        productos = (query
                     .order_by(Producto.id.desc())
                     .offset((page - 1) * per_page)
                     .limit(per_page)
                     .all())

        items = []
        for p in productos:
            # p.precio podría ser Decimal; conviértelo a float para JSON
            try:
                precio = float(p.precio) if p.precio is not None else None
            except Exception:
                precio = None
            items.append({
                "id": p.id,
                "nombre": p.nombre,
                "precio": precio,
                "activo": bool(getattr(p, "activo", True)),
                "categoria": getattr(p.categoria, "nombre", None) if hasattr(p, "categoria") else None,
                "presentacion": getattr(p.presentacion, "nombre", None) if hasattr(p, "presentacion") else None,
            })

        return jsonify({
            "total": total,
            "page": page,
            "per_page": per_page,
            "items": items
        }), 200
    finally:
        db.close()

# -----------------------------
# Crear producto
# -----------------------------
@producto_bp.post("/")
@jwt_required()
def create_producto():
    db = SessionLocal()
    data = request.get_json(silent=True) or {}
    try:
        nombre = (data.get("nombre") or "").strip()
        precio = data.get("precio")
        categoria_id = data.get("categoria_id")
        presentacion_id = data.get("presentacion_id")
        activo = data.get("activo", True)

        if not nombre:
            return jsonify({"error": "nombre es requerido"}), 400
        if precio is None:
            return jsonify({"error": "precio es requerido"}), 400
        # Unicidad por nombre
        if db.query(Producto).filter(Producto.nombre == nombre).first():
            return jsonify({"error": "El producto ya existe"}), 400

        nuevo = Producto(
            nombre=nombre,
            precio=precio,
            categoria_id=categoria_id,
            presentacion_id=presentacion_id,
            activo=activo
        )
        db.add(nuevo)
        db.commit()
        db.refresh(nuevo)
        return jsonify({
            "message": "Producto creado",
            "data": {"id": nuevo.id, "nombre": nuevo.nombre}
        }), 201

    except IntegrityError:
        db.rollback()
        return jsonify({"error": "Violación de integridad (posible nombre duplicado)"}), 400
    finally:
        db.close()

# -----------------------------
# Editar producto
# -----------------------------
@producto_bp.put("/<int:id>")
@jwt_required()
def update_producto(id: int):
    db = SessionLocal()
    data = request.get_json(silent=True) or {}
    try:
        producto = db.get(Producto, id)
        if not producto:
            return jsonify({"error": "Producto no encontrado"}), 404

        nuevo_nombre = data.get("nombre", producto.nombre)
        # Si cambia el nombre, verificar unicidad
        if nuevo_nombre != producto.nombre:
            if db.query(Producto).filter(Producto.nombre == nuevo_nombre).first():
                return jsonify({"error": "El producto ya existe"}), 400
            if not (nuevo_nombre or "").strip():
                return jsonify({"error": "nombre no puede estar vacío"}), 400

        # Actualizaciones
        producto.nombre = (nuevo_nombre or "").strip()
        if "precio" in data:
            producto.precio = data["precio"]
        if "categoria_id" in data:
            producto.categoria_id = data["categoria_id"]
        if "presentacion_id" in data:
            producto.presentacion_id = data["presentacion_id"]
        if "activo" in data:
            producto.activo = bool(data["activo"])

        db.commit()
        db.refresh(producto)
        return jsonify({
            "message": "Producto actualizado",
            "data": {"id": producto.id, "nombre": producto.nombre}
        }), 200

    except IntegrityError:
        db.rollback()
        return jsonify({"error": "Violación de integridad (posible nombre duplicado)"}), 400
    finally:
        db.close()

# -----------------------------
# Eliminar producto
# -----------------------------
@producto_bp.delete("/<int:id>")
@jwt_required()
def delete_producto(id: int):
    db = SessionLocal()
    try:
        producto = db.get(Producto, id)
        if not producto:
            return jsonify({"error": "Producto no encontrado"}), 404

        db.delete(producto)
        db.commit()
        return jsonify({"message": "Producto eliminado"}), 200
    finally:
        db.close()


@producto_bp.get("")
@producto_bp.get("/")
@jwt_required()
def list_productos():
    from sqlalchemy import func
    db = SessionLocal()
    try:
        page = int((request.args.get("page") or 1))
        per_page = int((request.args.get("per_page") or 10))
        search = (request.args.get("search") or "").strip()
        q = db.query(Producto)
        if search:
            try:
                q = q.filter(Producto.nombre.ilike(f"%{search}%"))
            except Exception:
                q = q.filter(func.lower(Producto.nombre).contains(search.lower()))
        total = q.count()
        items = (q.order_by(Producto.id.desc())
                   .offset((page-1)*per_page)
                   .limit(per_page).all())
        return jsonify({
            "total": total,
            "page": page,
            "per_page": per_page,
            "items": [{
                "id": r.id,
                "nombre": r.nombre,
                "precio": float(r.precio),
                "categoria_id": r.categoria_id,
                "presentacion_id": r.presentacion_id,
                "activo": r.activo
            } for r in items]
        })
    finally:
        db.close()
