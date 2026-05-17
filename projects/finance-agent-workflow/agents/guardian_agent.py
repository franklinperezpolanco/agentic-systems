
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from state import TransactionState
from settings import OPENAI_MODEL

SYSTEM_PROMPT = """Eres un clasificador de intención para un sistema de finanzas personales.

Responde ÚNICAMENTE con una de estas tres palabras, sin explicación, sin puntos, sin espacios:
- TRANSACCION → el mensaje describe movimientos de dinero para registrar
- ANALISIS    → el mensaje pide análisis, resumen, reporte o consejo sobre sus finanzas
- OTRO        → cualquier otra cosa

Ejemplos TRANSACCION:
- "Pagué $45 en el super con la Visa"
- "Transferí $300 a ahorros"
- "El 2 de abril gasté $80 en gasolina"
- un extracto bancario con fechas y montos

Ejemplos ANALISIS:
- "analiza mis movimientos"
- "mis gastos de este mes"
- "cómo voy con mis finanzas"
- "en qué estoy gastando más"
- "dame un resumen"
- "qué me recomiendas"

Ejemplos OTRO:
- "cuanto es 2 + 2"
- "hola"
- "cómo estás"
- "qué puedes hacer"
"""


def run_guardian_agent(state: TransactionState) -> dict:
    raw = state["raw_input"]

    # archivos siempre pasan directo como transacción
    # el guardián solo filtra texto libre
    if raw["source_type"] in ("csv", "pdf", "image"):
        return {"intent": "TRANSACCION"}

    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=raw["raw_content"])
    ])

    intent = response.content.strip().upper()
    #print(f"[Guardian] intención detectada: {intent}")

    # si el LLM devuelve algo inesperado, tratarlo como OTRO
    if intent not in ("TRANSACCION", "ANALISIS", "OTRO"):
        intent = "OTRO"

    return {"intent": intent}