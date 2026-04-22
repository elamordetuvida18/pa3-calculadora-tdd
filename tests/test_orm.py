import pytest
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.models import Base, CalculoDB, guardar_calculo, cargar_todos, limpiar_historial
from src.calculadora_propinas import calcular_propina

@pytest.fixture
def temp_db(tmp_path):
    """Crea una base de datos temporal usando tmp_path (funciona en Windows)."""
    db_file = tmp_path / "test.db"
    engine = create_engine(f'sqlite:///{db_file}')
    Base.metadata.create_all(engine)
    
    # Guardar el engine original y reemplazar el global de models temporalmente
    import src.models as models
    original_engine = models.engine
    original_session = models.SessionLocal
    models.engine = engine
    models.SessionLocal = sessionmaker(bind=engine)
    
    yield db_file
    
    # Restaurar
    models.engine = original_engine
    models.SessionLocal = original_session

def test_guardar_y_cargar(temp_db):
    calc = calcular_propina(100, 15, 2)
    guardar_calculo(calc)
    lista = cargar_todos()
    assert len(lista) == 1
    assert lista[0].total_con_propina == 115.0

def test_limpiar(temp_db):
    guardar_calculo(calcular_propina(50, 10, 1))
    guardar_calculo(calcular_propina(80, 20, 2))
    assert len(cargar_todos()) == 2
    limpiar_historial()
    assert len(cargar_todos()) == 0
