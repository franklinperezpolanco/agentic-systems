# Registra las transacciones al CSV usando las tools correspondientes. 
from state import TransactionState, Transaction
from tools.csv_tools import save_transaction, save_transfer


def _write_transaction(tx: Transaction):
    """Llama la tool correcta según el tipo."""
    if tx["type"] == "Transfer":
        save_transfer.invoke({
            "fecha":        tx["fecha"],
            "name":         tx["name"],
            "from_account": tx["from_account"],
            "to_account":   tx["to_account"],
            "amount":       tx["amount"],
            "description":  tx.get("description", "")
        })
    else:
        save_transaction.invoke({
            "fecha":        tx["fecha"],
            "type":         tx["type"],
            "name":         tx["name"],
            "account":      tx["account"],
            "category_sub": tx["category_sub"],
            "amount":       tx["amount"],
            "description":  tx.get("description", "")
        })


def run_writer_node(state: TransactionState) -> dict:
    """Nodo del grafo. Escribe todas las transacciones válidas al CSV."""

    for tx in state["transactions"]:
        _write_transaction(tx)

    return {"saved": True}