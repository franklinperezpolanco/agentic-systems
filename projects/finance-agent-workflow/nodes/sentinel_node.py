# Nodo Sentinel para enmascarar datos sensibles antes de que lleguen al LLM.
# Por ahora solo enmascara números de tarjeta de crédito/débito, pero se pueden agregar otras funciones de seguridad.
import re
from state import TransactionState


def _mask_card(number: str) -> str:
    """Deja visibles solo los últimos 4 dígitos."""
    digits = re.sub(r'[ -]', '', number)
    return f"****-****-****-{digits[-4:]}"


def _mask_cards(text: str) -> str:
    """Enmascara números de tarjeta de crédito/débito (13-19 dígitos)."""
    pattern = r'\b(?:\d[ -]?){13,19}\b'
    return re.sub(pattern, lambda m: _mask_card(m.group()), text)


def run_sentinel_node(state: TransactionState) -> dict:
    """
    Nodo de seguridad. Enmascara números de tarjeta
    antes de que el contenido llegue al LLM.
    """
    raw_input   = state["raw_input"]
    source_type = raw_input["source_type"]

    if source_type in ("image", "pdf"):
        return {}

    original = raw_input["raw_content"]
    masked   = _mask_cards(original)

    #print(f"[Sentinel] original:   {original}")  
    #print(f"[Sentinel] enmascarado: {masked}")    

    if original != masked:
        print("[Sentinel] números de tarjeta enmascarados")

    return {
        "raw_input": {
            **raw_input,
            "raw_content": masked
        }
    }