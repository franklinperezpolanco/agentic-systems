# Validaciones y chequeos sobre las transacciones antes de guardarlas.
import csv
import os
from state import TransactionState, Transaction
from config import ACCOUNT_NAMES
from settings import CSV_PATH



#ACCOUNT_NAMES_LOWER = [a.lower() for a in ACCOUNT_NAMES]

def _load_existing() -> list[dict]:
    """Carga las transacciones existentes del CSV para comparar."""
    if not os.path.exists(CSV_PATH):
        return []
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _is_duplicate(tx: Transaction, existing: list[dict]) -> bool:
    """
    Considera duplicado si coinciden fecha, name y amount.
    Para transfers compara también from_account.
    """
    for row in existing:
        same_fecha  = row["fecha"] == tx["fecha"]
        same_name   = row["Name"] == tx["name"]
        same_amount = float(row["Amount"]) == abs(tx["amount"])

        if tx["type"] == "Transfer":
            same_account = row["Account"] == tx["from_account"]
            if same_fecha and same_name and same_amount and same_account:
                return True
        else:
            if same_fecha and same_name and same_amount:
                return True

    return False


def _validate_transaction(tx: Transaction, existing: list[dict]) -> list[str]:
    """
    Valida una transacción individual.
    Retorna lista de errores encontrados (vacía si todo está bien).
    """
    errors = []

    # --- campos obligatorios ---
    if not tx.get("fecha"):
        errors.append(f"[{tx.get('name', '?')}] fecha vacía")

    if not tx.get("name"):
        errors.append(f"[{tx.get('fecha', '?')}] name vacío")

    if tx.get("amount") is None:
        errors.append(f"[{tx.get('name', '?')}] amount vacío")

    if tx.get("amount", 0) == 0:
        errors.append(f"[{tx.get('name', '?')}] amount es cero")

    # --- type válido ---
    if tx.get("type") not in ("Income", "Expense", "Transfer"):
        errors.append(f"[{tx.get('name', '?')}] type inválido: {tx.get('type')}")

    # --- cuenta existe en config ---
    if tx.get("type") == "Transfer":
        if tx.get("from_account") not in ACCOUNT_NAMES:
            errors.append(
                f"[{tx.get('name')}] from_account desconocida: {tx.get('from_account')}"
            )
        if tx.get("to_account") not in ACCOUNT_NAMES:
            errors.append(
                f"[{tx.get('name')}] to_account desconocida: {tx.get('to_account')}"
            )
        if tx.get("from_account") == tx.get("to_account"):
            errors.append(
                f"[{tx.get('name')}] from_account y to_account son iguales"
            )
    else:
        if tx.get("account") not in ACCOUNT_NAMES:
            errors.append(
                f"[{tx.get('name')}] account desconocida: {tx.get('account')}"
            )

    # --- duplicado ---
    if not errors and _is_duplicate(tx, existing):
        errors.append(
            f"[{tx.get('fecha')}] [{tx.get('name')}] posible duplicado"
        )

    return errors


def run_validator_agent(state: TransactionState) -> dict:
    """Nodo del grafo. Valida todas las transacciones y acumula errores."""

    transactions = state["transactions"]
    existing     = _load_existing()
    all_errors   = []

    for tx in transactions:
        errors = _validate_transaction(tx, existing)
        all_errors.extend(errors)

    return {"validation_errors": all_errors}