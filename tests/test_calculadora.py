import pytest
from src.calculadora_propinas import calcular_propina, fmt_moneda

def test_propina_10():
    res = calcular_propina(100, 10, 1)
    assert res.total_con_propina == 110.0

def test_division():
    res = calcular_propina(100, 20, 4)
    assert res.total_por_persona == 30.0

@pytest.mark.parametrize("monto,propina,personas,esperado", [
    (200, 15, 2, 230.0),
    (50, 0, 1, 50.0),
])
def test_varios(monto, propina, personas, esperado):
    assert calcular_propina(monto, propina, personas).total_con_propina == esperado

def test_monto_negativo():
    with pytest.raises(ValueError):
        calcular_propina(-10, 10, 1)

def test_fmt_moneda():
    assert fmt_moneda(1234.56) == "S/ 1,234.56"
