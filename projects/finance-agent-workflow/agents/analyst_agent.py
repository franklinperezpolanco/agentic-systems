
import csv
import os
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from state import TransactionState
from settings import CSV_PATH
from settings import OPENAI_MODEL

# Para este ejemplo se está usando el csv completo.
# Tarea: Se pueden crear @tools especificos para cargar por ejemplo solo los balances para que el agente solo reciba un resumen financiero.

SYSTEM_PROMPT = """Eres un asesor financiero personal amigable y directo.

Recibirás las transacciones del usuario en formato CSV y su pregunta.
Tu trabajo es:

1. RESUMEN — cifras clave del período:
   - Total ingresos, total gastos, balance
   - Top 3 categorías donde más gastó con montos
   - Cuenta con más movimientos

2. ANÁLISIS — patrones que detectes:
   - Gastos recurrentes o inusuales
   - Días o semanas con más gasto
   - Comparación entre cuentas si aplica

3. ORIENTACIÓN — 3 recomendaciones concretas y accionables:
   - Basadas en los datos reales, no genéricas
   - Específicas: menciona montos y categorías reales del usuario

Tono: directo, amigable, sin tecnicismos.
Usa emojis con moderación para hacer el texto más legible.
Si no hay suficientes datos para analizar, dilo claramente y pide
que registre más transacciones primero.
"""


def _load_csv_as_text(period: str = "all") -> str:
    """Carga el CSV y opcionalmente filtra por mes actual."""
    if not os.path.exists(CSV_PATH):
        return ""

    rows = []
    current_month = datetime.now().strftime("%Y-%m")

    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if period == "current_month":
                if row["fecha"].startswith(current_month):
                    rows.append(row)
            else:
                rows.append(row)

    if not rows:
        return ""

    lines = ["fecha,Type,Name,Account,CategorySub,Amount"]
    for r in rows:
        lines.append(
            f"{r['fecha']},{r['Type']},{r['Name']},"
            f"{r['Account']},{r['CategorySub']},{r['Amount']}"
        )
    return "\n".join(lines)


def _detect_period(query: str) -> str:
    """Detecta si el usuario pide un período específico."""
    query_lower = query.lower()
    if any(w in query_lower for w in ["este mes", "mes actual", "este período", "este periodo"]):
        return "current_month"
    return "all"


def run_analyst_agent(state: TransactionState) -> dict:
    query  = state["raw_input"]["raw_content"]
    period = _detect_period(query)
    csv_text = _load_csv_as_text(period)

    print(f"[Analyst] período: {period}")

    if not csv_text:
        mensaje = (
            "No encontré transacciones registradas"
            + (" para este mes." if period == "current_month" else ".")
            + " Registra algunos movimientos primero y luego te hago el análisis."
        )
        return {"response_message": mensaje}

    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0.3)

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"""
Pregunta del usuario: {query}

Transacciones registradas:
{csv_text}
        """)
    ])

    return {"response_message": response.content}