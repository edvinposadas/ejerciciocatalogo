from app.models.user_model import User
from app.db.base import SessionLocal
from werkzeug.security import generate_password_hash

# Datos del usuario
username = "pepe"
password_plain = "123456"

# Crear hash de la contraseña
password_hashed = generate_password_hash(password_plain, method="scrypt")

# Iniciar sesión de DB
session = SessionLocal()

# Buscar si el usuario ya existe
user = session.query(User).filter(User.username == username).first()

if user:
    # Si existe, actualizar contraseña
    user.password = password_hashed
    print(f"Usuario '{username}' ya existía. Contraseña actualizada.")
else:
    # Si no existe, crear nuevo usuario
    new_user = User(username=username, password=password_hashed)
    session.add(new_user)
    print(f"Usuario '{username}' creado con contraseña '{password_plain}'.")

# Guardar cambios
session.commit()
session.close()
