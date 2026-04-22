import csv
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, HRFlowable

from src.models import guardar_calculo, cargar_todos, limpiar_historial

# ─── Configuración ─────────────────────────────────────────────
VERSION = "3.0-TDD"
MONEDA_SIMBOLO = "S/"
MAX_HISTORIAL = 50
SEPARADOR = "═" * 42
PROPINAS_RAPIDAS = [10, 15, 18, 20, 25]
EQUIPO = ["Edgar Romario", "Compañero2", "Compañero3"]

class Estilo:
    RESET    = "\033[0m"
    NEGRITA  = "\033[1m"
    AZUL     = "\033[94m"
    VERDE    = "\033[92m"
    AMARILLO = "\033[93m"
    ROJO     = "\033[91m"
    GRIS     = "\033[90m"

# ─── Modelo de datos ──────────────────────────────────────────
@dataclass
class Calculo:
    fecha: str
    total_original: float
    propina_pct: float
    personas: int
    total_con_propina: float
    total_por_persona: float

# ─── Lógica de negocio ────────────────────────────────────────
def calcular_propina(monto: float, propina_pct: float, personas: int) -> Calculo:
    if monto <= 0:
        raise ValueError("El monto debe ser mayor a 0.")
    if not (0 <= propina_pct <= 100):
        raise ValueError("La propina debe estar entre 0% y 100%.")
    if personas < 1:
        raise ValueError("Debe haber al menos 1 persona.")

    total_con_propina = monto * (1 + propina_pct / 100)
    total_por_persona = total_con_propina / personas

    return Calculo(
        fecha=datetime.now().strftime("%Y-%m-%d %H:%M"),
        total_original=round(monto, 2),
        propina_pct=round(propina_pct, 2),
        personas=personas,
        total_con_propina=round(total_con_propina, 2),
        total_por_persona=round(total_por_persona, 2),
    )

def fmt_moneda(valor: float) -> str:
    return f"{MONEDA_SIMBOLO} {valor:,.2f}"

# ─── Helpers de input validado ────────────────────────────────
def _pedir_float(prompt: str, minimo: float = 0, maximo: float = float("inf")) -> float:
    while True:
        raw = input(prompt).strip().replace(",", ".")
        try:
            valor = float(raw)
            if not (minimo < valor <= maximo):
                raise ValueError
            return valor
        except ValueError:
            print(f"  ⚠  Ingresa un número entre {minimo} y {maximo}.")

def _pedir_int(prompt: str, minimo: int = 1, maximo: int = 9999) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            valor = int(raw)
            if not (minimo <= valor <= maximo):
                raise ValueError
            return valor
        except ValueError:
            print(f"  ⚠  Ingresa un número entero entre {minimo} y {maximo}.")

def _pedir_propina() -> float:
    opciones = "  ".join(f"[{p}%]" for p in PROPINAS_RAPIDAS)
    print(f"\n  Propinas rápidas: {opciones}")
    print("  O escribe cualquier porcentaje (0–100).")
    return _pedir_float("  ➤ Propina (%): ", minimo=-1, maximo=100)

# ─── Clase principal ──────────────────────────────────────────
class CalculadoraPropinas:
    def __init__(self) -> None:
        self.historial: List[Calculo] = cargar_todos()

    def mostrar_menu(self) -> None:
        print(f"\n{SEPARADOR}")
        print(f"  💰  CALCULADORA DE PROPINAS v{VERSION}")
        print(SEPARADOR)
        print("  [1] ➕ Nuevo cálculo")
        print("  [2] 📋 Ver historial")
        print("  [3] 🗑️  Limpiar historial")
        print("  [4] 📤 Exportar CSV")
        print("  [5] 📄 Exportar PDF")
        print("  [6] 📊 Estadísticas")
        print("  [7] ❌ Salir")
        print(SEPARADOR)

    def _procesar_nuevo_calculo(self) -> None:
        print(f"\n{SEPARADOR}")
        print("  NUEVO CÁLCULO")
        print(SEPARADOR)
        monto = _pedir_float("  ➤ Total de la cuenta: ", minimo=0)
        propina_pct = _pedir_propina()
        personas = _pedir_int("  ➤ Número de personas: ", minimo=1)
        try:
            resultado = calcular_propina(monto, propina_pct, personas)
        except ValueError as e:
            print(f"  ✖  {e}")
            return
        self._mostrar_resultado(resultado)
        self._agregar_al_historial(resultado)
        input("\n  ⏎ Presiona Enter para continuar...")

    def _mostrar_resultado(self, c: Calculo) -> None:
        propina_monto = c.total_con_propina - c.total_original
        print(f"\n{SEPARADOR}")
        print("  RESULTADO")
        print(SEPARADOR)
        print(f"  {'Subtotal:':<22} {fmt_moneda(c.total_original):>12}")
        print(f"  {'Propina ({:.0f}%):'.format(c.propina_pct):<22} {fmt_moneda(propina_monto):>12}")
        print(f"  {'Total con propina:':<22} {fmt_moneda(c.total_con_propina):>12}")
        if c.personas > 1:
            print(SEPARADOR)
            print(f"  {'Por persona ({} pers.):'.format(c.personas):<22} {fmt_moneda(c.total_por_persona):>12}")
        print(SEPARADOR)

    def _agregar_al_historial(self, calculo: Calculo) -> None:
        self.historial.append(calculo)
        if len(self.historial) > MAX_HISTORIAL:
            self.historial = self.historial[-MAX_HISTORIAL:]
        guardar_calculo(calculo)

    def mostrar_historial(self) -> None:
        if not self.historial:
            print("  ℹ  El historial está vacío.")
            return
        print(f"\n{SEPARADOR}")
        print(f"  HISTORIAL ({len(self.historial)} registros)")
        print(SEPARADOR)
        print(f"  {'Fecha':<17} {'Total':>10} {'Prop':>6} {'Pers':>5} {'Por persona':>12}")
        print(f"  {'─'*17} {'─'*10} {'─'*6} {'─'*5} {'─'*12}")
        for c in reversed(self.historial):
            print(
                f"  {c.fecha:<17} "
                f"{fmt_moneda(c.total_con_propina):>10} "
                f"{c.propina_pct:>5.0f}% "
                f"{c.personas:>5} "
                f"{fmt_moneda(c.total_por_persona):>12}"
            )
        print(SEPARADOR)
        input("\n  ⏎ Presiona Enter para continuar...")

    def limpiar_historial(self) -> None:
        if not self.historial:
            print("  ℹ  El historial ya está vacío.")
            return
        confirm = input(f"  🗑️  Confirmar limpieza de {len(self.historial)} registro(s)? [s/N]: ").strip().lower()
        if confirm == "s":
            limpiar_historial()
            self.historial.clear()
            print("  ✅ Historial limpiado correctamente.")
        else:
            print("  ℹ  Operación cancelada.")

    def exportar_csv(self) -> None:
        if not self.historial:
            print("  ⚠  No hay datos para exportar.")
            return
        archivo_csv = Path("historial_tip_calculator.csv")
        try:
            with archivo_csv.open("w", newline="", encoding="utf-8") as f:
                fieldnames = ["fecha", "total_original", "propina_pct", "personas", "total_con_propina", "total_por_persona"]
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(asdict(c) for c in sorted(self.historial, key=lambda x: x.fecha, reverse=True))
            print(f"  ✅ Exportado: {archivo_csv.resolve()}")
        except OSError as e:
            print(f"  ✖  Error exportando CSV: {e}")

    def exportar_pdf(self) -> None:
        if not self.historial:
            print("  ⚠  No hay datos para exportar.")
            return
        archivo_pdf = Path("historial_tip_calculator.pdf")
        try:
            from reportlab.platypus import Spacer
            doc = SimpleDocTemplate(str(archivo_pdf), pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            story.append(Paragraph(f"Calculadora de Propinas v{VERSION}", styles["Title"]))
            story.append(Spacer(1, 12))
            # Tabla simple
            data = [["Fecha", "Total", "Propina", "Personas"]]
            for c in self.historial[-20:]:  # últimos 20 para no saturar
                data.append([c.fecha, fmt_moneda(c.total_con_propina), f"{c.propina_pct}%", str(c.personas)])
            table = Table(data)
            story.append(table)
            doc.build(story)
            print(f"  ✅ PDF exportado: {archivo_pdf.resolve()}")
        except Exception as e:
            print(f"  ✖  Error exportando PDF: {e}")

    def mostrar_estadisticas(self) -> None:
        if not self.historial:
            print("  ℹ  Sin datos para estadísticas.")
            return
        total_gastado = sum(c.total_con_propina for c in self.historial)
        propina_prom = sum(c.propina_pct for c in self.historial) / len(self.historial)
        print(f"\n{SEPARADOR}")
        print("  ESTADÍSTICAS")
        print(SEPARADOR)
        print(f"  Total gastado: {fmt_moneda(total_gastado)}")
        print(f"  Propina promedio: {propina_prom:.1f}%")
        print(f"  Nº de cálculos: {len(self.historial)}")
        print(SEPARADOR)
        input("  ⏎ Presiona Enter para continuar...")

    def ejecutar(self) -> None:
        equipo_str = " | ".join(EQUIPO)
        print(f"\n  {Estilo.AZUL}{Estilo.NEGRITA}💰 BIENVENIDO A CALCULADORA DE PROPINAS v{VERSION}{Estilo.RESET}")
        print(f"  💱 Moneda: {MONEDA_SIMBOLO} | Límite: {MAX_HISTORIAL} registros")
        print(f"  {Estilo.GRIS}👥 Equipo: {equipo_str}{Estilo.RESET}")
        print(f"  {Estilo.GRIS}💾 {len(self.historial)} registro(s) cargado(s) desde disco.{Estilo.RESET}")

        while True:
            self.mostrar_menu()
            opcion = input("  ➤ Elige una opción [1-7]: ").strip()
            if opcion == "1":
                self._procesar_nuevo_calculo()
            elif opcion == "2":
                self.mostrar_historial()
            elif opcion == "3":
                self.limpiar_historial()
            elif opcion == "4":
                self.exportar_csv()
                input("\n  ⏎ Presiona Enter para continuar...")
            elif opcion == "5":
                self.exportar_pdf()
                input("\n  ⏎ Presiona Enter para continuar...")
            elif opcion == "6":
                self.mostrar_estadisticas()
            elif opcion == "7":
                print(f"\n{SEPARADOR}\n  ¡Hasta luego! 👋\n{SEPARADOR}")
                break
            else:
                print("  ⚠  Opción inválida. Usa 1–7.")

# ─── Punto de entrada ─────────────────────────────────────────
if __name__ == "__main__":
    import sys
    if "--test" in sys.argv:
        print("Ejecuta 'python -m pytest tests/' para las pruebas unitarias.")
    else:
        CalculadoraPropinas().ejecutar()
