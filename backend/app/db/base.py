from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
 
DATABASE_URL = "postgresql+psycopg2://postgres:Posadas123@localhost:5432/catalogoweb"

engine = create_engine(
    DATABASE_URL,
    echo=True   
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Importar todos los modelos para que se registren en Base
from app.models.user_model import User
from app.models.categoria_model import Categoria
from app.models.presentacion_model import Presentacion
from app.models.producto_model import Producto

def init_db():
    Base.metadata.create_all(bind=engine)
