# Este agente se encarga de clasificar las transacciones.
# Se puede mejorar la sección de Categorías, por ejemplo que el usuario defina sus propias categorias y el LLM pueda clasificarlas. Por ahora es un set fijo de categorías sugeridas.

import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from state import TransactionState, Transaction, ParsedTransaction
from config import ACCOUNT_NAMES, TRANSFER_RULES
from settings import OPENAI_MODEL

SYSTEM_PROMPT = """Eres un agente clasificador de transacciones financieras personales.

Para cada transacción debes determinar:
1. type: "Income" | "Expense" | "Transfer"
2. name: descripción limpia y legible (no la descripción cruda del banco)
3. account: cuenta canónica donde ocurre la transacción
4. category_sub: categoría específica del gasto o ingreso
5. from_account / to_account: solo si es Transfer

Cuentas registradas del usuario: {account_names}

Categorías sugeridas para Expense:
Supermercado, Restaurante, Gasolina, Transporte, Farmacia, Salud,
Entretenimiento, Ropa, Servicios, Suscripciones, Educación, Otros

Categorías sugeridas para Income:
Salario, Inversiones, Reembolso, Intereses, Otros

Reglas:
- Transfer SOLO si el dinero se mueve entre las cuentas registradas del usuario
- Si paga con tarjeta a un tercero → Expense
- Si recibe dinero de un tercero → Income
- name debe ser legible, no el código crudo del banco
- account debe ser exactamente uno de los nombres de cuentas registradas
- Si es Transfer: from_account y to_account deben ser cuentas registradas
- Si no es Transfer: from_account y to_account deben ser null

Devuelve ÚNICAMENTE un array JSON sin explicaciones ni markdown:
[
  {{
    "type": "Expense",
    "name": "Super Riba Smith",
    "account": "Tarjeta de Crédito",
    "category_sub": "Supermercado",
    "amount": 45.80,
    "fecha": "2026-04-01",
    "description": "",
    "from_account": null,
    "to_account": null
  }}
]
"""


def _check_transfer_rules(description: str) -> dict | None:
    """
    Verifica si la descripción coincide con una regla fija de transferencia.
    Si hay match, retorna from_account y to_account directamente.
    Sin LLM.
    """
    description_lower = description.lower()
    for rule in TRANSFER_RULES:
        if any(kw.lower() in description_lower for kw in rule["keywords"]):
            return {
                "from_account": rule["from_account"],
                "to_account": rule["to_account"]
            }
    return None


def _apply_transfer_rule(parsed: ParsedTransaction, rule: dict) -> Transaction:
    """Construye una Transaction de tipo Transfer usando la regla fija."""
    return {
        "fecha": parsed["fecha"],
        "type": "Transfer",
        "name": parsed["raw_description"],
        "account": rule["from_account"],
        "category_sub": "Transferencia",
        "amount": parsed["amount"],
        "description": "",
        "from_account": rule["from_account"],
        "to_account": rule["to_account"]
    }


def run_classifier_agent(state: TransactionState) -> dict:
    """Nodo del grafo. Clasifica, categoriza y asigna cuentas."""

    parsed_list = state["parsed_transactions"]
    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)

    rule_based: list[Transaction] = []   # resueltas sin LLM
    needs_llm: list[ParsedTransaction] = []  # necesitan LLM

    # primero revisamos reglas fijas relacionadas a transferencias entre cuentas. Para saber cual es la cuenta origen y destino sin necesidad de LLM.
    for parsed in parsed_list:
        rule = _check_transfer_rules(parsed["raw_description"])
        print (f"Revisando regla para: '{parsed['raw_description']}' → {rule}")
        if rule:
            rule_based.append(_apply_transfer_rule(parsed, rule))
        else:
            needs_llm.append(parsed)

    llm_based: list[Transaction] = []

    # solo llamamos al LLM para las que no tuvieron match
    if needs_llm:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT.format(
                account_names=ACCOUNT_NAMES
            )),
            HumanMessage(content=json.dumps(needs_llm, ensure_ascii=False))
        ]

        response = llm.invoke(messages)

        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]

        llm_based = json.loads(content)

    all_transactions = rule_based + llm_based

    return {"transactions": all_transactions}