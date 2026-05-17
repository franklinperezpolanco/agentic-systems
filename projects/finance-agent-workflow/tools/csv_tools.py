# Herramientas que utilizan los agentes para interactuar con el CSV de finanzas.
# Por ahora solo el agente parser, pero podrían usarlo otros agentes para validar o corregir
# Estas herrmiientas ayudan a no usar IA en todo
import csv
import os
from typing import Optional
from langchain_core.tools import tool
from settings import CSV_PATH


FIELDNAMES = ["fecha", "Type", "Name", "Account", "CategoryMain", "CategorySub", "Amount", "Description"]


def _append_rows(rows: list[dict]):
    """Función interna, no es tool. Escribe filas en el CSV."""
    exists = os.path.exists(CSV_PATH)
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if not exists:
            writer.writeheader()
        for row in rows:
            writer.writerow(row)


@tool
def save_transaction(
    fecha: str,
    type: str,
    name: str,
    account: str,
    category_sub: str,
    amount: float,
    description: str = ""
) -> str:
    """
    Guarda una transacción Income o Expense en el CSV de finanzas.
    No usar para transferencias entre cuentas propias.
    """
    row = {
        "fecha": fecha,
        "Type": type,
        "Name": name,
        "Account": account,
        "CategoryMain": "",
        "CategorySub": category_sub,
        "Amount": amount,
        "Description": description
    }
    _append_rows([row])
    return f"OK | {type} | {name} | {amount}"


@tool
def save_transfer(
    fecha: str,
    name: str,
    from_account: str,
    to_account: str,
    amount: float,
    description: str = ""
) -> str:
    """
    Guarda una transferencia entre cuentas propias como DOS filas en el CSV.
    Ambas filas usan Type=Transfer.
    Amount negativo en cuenta origen, positivo en cuenta destino.
    """
    rows = [
        {
            "fecha": fecha,
            "Type": "Transfer",
            "Name": f"Transfer out: {name}",
            "Account": from_account,
            "CategoryMain": "",
            "CategorySub": "Transferencia",
            "Amount": -amount,
            "Description": f"→ {to_account} | {description}"
        },
        {
            "fecha": fecha,
            "Type": "Transfer",
            "Name": f"Transfer in: {name}",
            "Account": to_account,
            "CategoryMain": "",
            "CategorySub": "Transferencia",
            "Amount": amount,
            "Description": f"← {from_account} | {description}"
        },
    ]
    _append_rows(rows)
    return f"OK | Transfer | {from_account} → {to_account} | {amount}"

# Con este tools el agente no necesita cargar el CSV entero ni razonar sobre duplicados
# Ahorra tiempo y tokens
@tool
def check_duplicate(fecha: str, name: str, amount: float) -> str:
    """
    Verifica si ya existe una transacción con la misma fecha, nombre y monto.
    Retorna 'duplicate_found' o 'no_duplicate'.
    """
    if not os.path.exists(CSV_PATH):
        return "no_duplicate"
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if (
                row["fecha"] == fecha
                and row["Name"] == name
                and float(row["Amount"]) == amount
            ):
                return "duplicate_found"
    return "no_duplicate"