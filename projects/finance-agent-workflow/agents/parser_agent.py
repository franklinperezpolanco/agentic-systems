
import json
import base64
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from settings import OPENAI_MODEL

from state import TransactionState, ParsedTransaction

# Uso este prompt paraa que pueda extraer transacciones bien definidas de estados bancarios
SYSTEM_PROMPT_BANK = """Eres un agente extractor de transacciones bancarias.
Tu única tarea es extraer transacciones y devolverlas como JSON.

Devuelve ÚNICAMENTE un array JSON con este formato, sin explicaciones ni markdown:
[
  {{
    "fecha": "YYYY-MM-DD",
    "raw_description": "descripción original exacta",
    "amount": 123.45,
    "raw_account": "Desconocida",
    "raw_type": "debit" | "credit" | "transfer" | null
  }}
]

Reglas:
- fecha siempre en formato YYYY-MM-DD
- amount siempre positivo
- Si el banco usa COMPRA, DÉBITO, PAGO → raw_type: "debit"
- Si el banco usa ABONO, CRÉDITO, DEPÓSITO → raw_type: "credit"
- Si detectas movimiento entre cuentas del mismo titular → raw_type: "transfer"
- Si no puedes determinar el tipo → raw_type: null
"""

# Este prompt es para cuando un usuario quiere registrar transacciones de gastos o ingresos que no estén en un formato bancario. Texto libre, como "ayer compré un café por $3"
SYSTEM_PROMPT_TEXT = """Eres un agente extractor de transacciones financieras
escritas en lenguaje natural y casual.

El usuario describe gastos, pagos o ingresos de forma libre.
Tu tarea es interpretar el texto y extraer la transacción.

Devuelve ÚNICAMENTE un array JSON con este formato, sin explicaciones ni markdown:
[
  {{
    "fecha": "YYYY-MM-DD",
    "raw_description": "descripción del gasto o pago",
    "amount": 123.45,
    "raw_account": "cuenta o medio de pago mencionado, o Desconocida",
    "raw_type": "debit" | "credit" | "transfer" | null
  }}
]

Reglas:
- Si no menciona fecha usa la fecha de hoy: {today}
- Si no menciona cuenta o medio de pago → raw_account: "Desconocida"
- Compras, pagos, gastos → raw_type: "debit"
- Ingresos, depósitos, cobros → raw_type: "credit"
- amount siempre positivo
- Si el texto describe múltiples transacciones extrae todas
- Si el monto tiene unidades calcula el total: "10 manzanas a $0.35" → amount: 3.50

Ejemplos:
- "compré café por $3"                              → amount: 3.00,        raw_type: "debit"
- "pagué $85 en el super con la visa"               → raw_account: "Visa", raw_type: "debit"
- "me pagaron $500 en efectivo"                     → raw_type: "credit"
- "compré en efectivo en el supermercado por $200"   → raw_account: "Cartera", raw_type: "debit"
"""


def _read_image_as_base64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def _build_message(source_type: str, raw_content: str) -> HumanMessage:
    """Construye el mensaje según el tipo de fuente."""

    if source_type == "image":
        image_data = _read_image_as_base64(raw_content)
        extension  = raw_content.split(".")[-1].lower()
        media_type = "image/png" if extension == "png" else "image/jpeg"
        return HumanMessage(content=[
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:{media_type};base64,{image_data}"
                }
            },
            {
                "type": "text",
                "text": "Extrae todas las transacciones de esta imagen."
            }
        ])

    elif source_type == "pdf":
        try:
            import pdfplumber
            with pdfplumber.open(raw_content) as pdf:
                text = "\n".join(
                    page.extract_text() or "" for page in pdf.pages
                )
        except ImportError:
            raise ImportError("Instala pdfplumber: pip install pdfplumber")
        return HumanMessage(content=f"Extrae todas las transacciones:\n\n{text}")

    elif source_type == "ofx":
        try:
            from ofxparse import OfxParser
            with open(raw_content, "rb") as f:
                ofx = OfxParser.parse(f)
            lines = []
            for account in ofx.accounts:
                for tx in account.statement.transactions:
                    lines.append(
                        f"{tx.date.strftime('%Y-%m-%d')} | "
                        f"{tx.memo} | "
                        f"{tx.amount} | "
                        f"{account.account_id}"
                    )
            text = "\n".join(lines)
        except ImportError:
            raise ImportError("Instala ofxparse: pip install ofxparse")
        return HumanMessage(content=f"Extrae todas las transacciones:\n\n{text}")

    else:
        # text, csv: raw_content ya es el texto directamente
        return HumanMessage(content=f"Extrae todas las transacciones:\n\n{raw_content}")


def run_parser_agent(state: TransactionState) -> dict:
    raw_input      = state["raw_input"]
    source_type    = raw_input["source_type"]
    raw_content    = raw_input["raw_content"]
    source_account = raw_input["source_account"] or ""

    #print(f"[Parser] raw_input completo: {raw_input}")
    #print(f"[Parser] source_account recibido: '{source_account}'")

    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)
    print(f"[Parser] modelo: {llm.model_name}")

    if source_type == "text":
        today         = datetime.now().strftime("%Y-%m-%d")
        account_hint  = f"La cuenta de pago es: {source_account}" if source_account else "Infiere la cuenta del texto o usa Desconocida si no se menciona"
        system_prompt = SYSTEM_PROMPT_TEXT.format(today=today, account_hint=account_hint)
    else:
        system_prompt = SYSTEM_PROMPT_BANK

    messages = [
        SystemMessage(content=system_prompt),
        _build_message(source_type, raw_content)
    ]

    response = llm.invoke(messages)
    #print(f"[Parser] respuesta cruda del LLM:\n{response.content}")

    content = response.content.strip()
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]

    parsed: list[ParsedTransaction] = json.loads(content)

    #fuerza raw_account con source_account si está definido
    if source_account:
        for tx in parsed:
            tx["raw_account"] = source_account

    #print(f"[Parser] transacciones extraídas: {parsed}")

    return {"parsed_transactions": parsed}