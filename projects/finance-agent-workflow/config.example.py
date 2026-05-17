# Copia este archivo como config.py y personaliza con tus cuentas y reglas
# cp config.example.py config.py

from typing import TypedDict


class AccountConfig(TypedDict):
    name: str
    aliases: list[str]


class TransferRule(TypedDict):
    keywords: list[str]
    from_account: str
    to_account: str

# Define tus cuentas y sus alias para que el LLM pueda identificarlas en las descripciones bancarias
# Esta lista es la que aparece en la página del chat del agente.
ACCOUNTS: list[AccountConfig] = [
    {
        "name": "SuperBanco", # cuenta de ahorros
        "aliases": ["savings", "ahorros", "cuenta ahorros"]
    },
    {
        "name": "Tarjeta de Credito", # tarjeta de crédito
        "aliases": ["visa", "mastercard", "credit card", "tarjeta"]
    },
    {
        "name": "Caja", # efectivo / cartera
        "aliases": ["cash", "efectivo", "cartera","retiro"]
    },
]
# Reglas de transferencia entre cuentas por ejemplo pagar la tarjeta desde SuperBanco a la cuenta Tarjeta de Crédito
TRANSFER_RULES: list[TransferRule] = [
    {
        "keywords": ["credit card payment", "pago tarjeta"],
        "from_account": "SuperBanco",
        "to_account": "Tarjeta de Credito"
    },
    {
        "keywords": ["atm withdrawal", "retiro cajero"],
        "from_account": "SuperBanco",
        "to_account": "Caja"
    },
]

# lista simple para usar en prompts y lógica
ACCOUNT_NAMES = [acc["name"] for acc in ACCOUNTS]