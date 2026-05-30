# database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Obtiene la ruta del directorio actual del script
basedir = os.path.abspath(os.path.dirname(__file__))

# Crea el motor de la base de datos SQLite en el directorio del proyecto
engine = create_engine('sqlite:///' + os.path.join(basedir, 'pos.db'))

# Crea una sesión de base de datos segura para subprocesos
db_session = scoped_session(sessionmaker(autocommit=False,
                                         autoflush=False,
                                         bind=engine))

# Base para que los modelos declarativos hereden
Base = declarative_base()
Base.query = db_session.query_property()

def init_db():
    # Importa aquí todos los modelos que necesitan ser creados
    import models
    print("Creando todas las tablas de la base de datos...")
    Base.metadata.create_all(bind=engine)
    print("Tablas creadas exitosamente.")