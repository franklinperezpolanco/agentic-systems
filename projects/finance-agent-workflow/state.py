# state.py
from typing import TypedDict, Optional, List, Annotated
import operator

class RawInput(TypedDict):
    source_type: str    # "pdf" | "csv" | "text" | "image" | "ofx"
    raw_content: str    # contenido crudo del archivo o texto
    source_name: str    # nombre descriptivo, ej: "Banco_Panama_marzo.pdf"
    source_account: str # Nombre de la cuenta definida por el usuario en config.py, ej: "Cuenta Corriente", "Cartera", "Visa", etc.

class ParsedTransaction(TypedDict):
    fecha: str
    raw_description: str
    amount: float
    raw_account: str
    raw_type: Optional[str]   # pista del banco: "debit", "credit", "transfer"

class Transaction(TypedDict):
    fecha: str                # formato "DD MMM YYYY", ej: "15 mar 2024"
    type: str                 # Income | Expense | Transfer
    name: str
    account: str
    category_sub: str
    amount: float
    description: Optional[str]
    # solo para transfers:
    from_account: Optional[str]
    to_account: Optional[str]

class TransactionState(TypedDict):
    # --- entrada ---
    raw_input: RawInput
    intent: str 
    # --- procesamiento intermedio ---
    parsed_transactions: List[ParsedTransaction]   # salida del Parser Agent
    transactions: List[Transaction]                # salida del Classifier + Category + Account

    # --- control ---
    validation_errors: Annotated[List[str], operator.add]  # acumula errores de todos los nodos
    saved: bool
    response_message: Optional[str] # Para responderle al usuario al final del proceso