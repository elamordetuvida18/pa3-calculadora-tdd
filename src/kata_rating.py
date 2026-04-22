RATING_MAP = {1: 0, 2: 5, 3: 10, 4: 15, 5: 20}

def calcular_por_rating(monto: float, rating: int, extra_pct: float = 0) -> float:
    if not 0 <= rating <= 5:
        raise ValueError("El rating debe estar entre 0 y 5")
    base_pct = RATING_MAP.get(rating, 0)
    total_pct = base_pct + extra_pct
    return round(monto * total_pct / 100, 2)
