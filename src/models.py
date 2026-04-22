from sqlalchemy import Column, Integer, Float, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dataclasses import asdict
from typing import List

Base = declarative_base()

class CalculoDB(Base):
    __tablename__ = 'calculos'
    id = Column(Integer, primary_key=True)
    fecha = Column(String, nullable=False)
    total_original = Column(Float, nullable=False)
    propina_pct = Column(Float, nullable=False)
    personas = Column(Integer, nullable=False)
    total_con_propina = Column(Float, nullable=False)
    total_por_persona = Column(Float, nullable=False)

# Base de datos SQLite local
engine = create_engine('sqlite:///historial_tip_calculator.db')
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(bind=engine)

# ---------- Funciones ORM ----------
def guardar_calculo(calculo):
    session = SessionLocal()
    nuevo = CalculoDB(**asdict(calculo))
    session.add(nuevo)
    session.commit()
    session.close()

def cargar_todos():
    from src.calculadora_propinas import Calculo
    session = SessionLocal()
    registros = session.query(CalculoDB).order_by(CalculoDB.fecha.desc()).all()
    session.close()
    resultado = []
    for r in registros:
        resultado.append(Calculo(
            fecha=r.fecha,
            total_original=r.total_original,
            propina_pct=r.propina_pct,
            personas=r.personas,
            total_con_propina=r.total_con_propina,
            total_por_persona=r.total_por_persona
        ))
    return resultado

def limpiar_historial():
    session = SessionLocal()
    session.query(CalculoDB).delete()
    session.commit()
    session.close()
