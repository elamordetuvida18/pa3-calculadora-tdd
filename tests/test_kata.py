import pytest
from src.kata_rating import calcular_por_rating

def test_rating_5():
    assert calcular_por_rating(100, 5) == 20.0

def test_rating_3():
    assert calcular_por_rating(200, 3) == 20.0

def test_rating_con_extra():
    assert calcular_por_rating(100, 4, extra_pct=5) == 20.0

def test_rating_invalido():
    with pytest.raises(ValueError):
        calcular_por_rating(100, 6)
