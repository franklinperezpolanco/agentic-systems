# graph.py
from langgraph.graph import StateGraph, END
from state import TransactionState
from agents.parser_agent import run_parser_agent
from agents.classifier_agent import run_classifier_agent
from agents.guardian_agent import run_guardian_agent
from agents.analyst_agent import run_analyst_agent
from nodes.validator_node import run_validator_agent
from nodes.writer_node import run_writer_node
from nodes.sentinel_node import run_sentinel_node
from langchain_openai import ChatOpenAI          
from langchain_core.messages import HumanMessage  
from settings import OPENAI_MODEL

# Valida la respuesta del guardian y decide la ruta a seguir en el workflow
def route_after_guardian(state: TransactionState) -> str:
    intent = state.get("intent", "OTRO")
    if intent == "TRANSACCION":
        return "es_transaccion"
    elif intent == "ANALISIS":
        return "es_analisis"
    return "no_es_transaccion"

#
def route_after_validation(state: TransactionState) -> str:
    if state["validation_errors"]:
        return "has_errors"
    return "no_errors"

#
def run_error_node(state: TransactionState) -> dict:
    print("\n⚠️  Se encontraron errores de validación:")
    for error in state["validation_errors"]:
        print(f"   • {error}")
    print("No se guardó ninguna transacción.\n")
    return {}

# Nodo para manejar casos donde la entrada del usuario no es una transacción ni un análisis financiero
def run_not_finance_node(state: TransactionState) -> dict:
    content = state["raw_input"]["raw_content"]
    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)
    response = llm.invoke([
        HumanMessage(content=f"""
            El usuario escribió: "{content}"
            Responde amablemente que solo puedes ayudar a registrar
            transacciones financieras y analizar sus finanzas. Si es otra pregunta dile que en este momento no lo puedes ayudar.
            Sé breve y cordial.
        """)
    ])
    return {"response_message": response.content}


# construir el grafo
builder = StateGraph(TransactionState)

# registrar nodos
builder.add_node("guardian",    run_guardian_agent)
builder.add_node("sentinel",    run_sentinel_node)
builder.add_node("parser",      run_parser_agent)
builder.add_node("classifier",  run_classifier_agent)
builder.add_node("validator",   run_validator_agent)
builder.add_node("writer",      run_writer_node)
builder.add_node("analyst",     run_analyst_agent)
builder.add_node("not_finance", run_not_finance_node)
builder.add_node("error",       run_error_node)

# **********************************************************************************************************************************************************************
# Aquí se define la dirección del workflow. 
# Siempre inicia el agente guardián para determinar la naturaleza de la entrada del usuario y luego se ramifica según corresponda.
# **********************************************************************************************************************************************************************
builder.set_entry_point("guardian")
# El agente guardian dirige el flujo hacia el sentinel, si la entrada es una transacción.
# Si es un análisis financiero, va directo al analista. Si no es ninguna de las dos, va a un agente que le reponde al usuario.
builder.add_conditional_edges(
    "guardian",
    route_after_guardian,
    {
        "es_transaccion":    "sentinel",
        "es_analisis":       "analyst",
        "no_es_transaccion": "not_finance"
    }
)

# Sentinel se utiliza para enmascarar datos, por ahora la Tarjeta de Crédito, antes de que vaya a un agente.
# Pueden agregar otras opciones
builder.add_edge("sentinel",   "parser")
builder.add_edge("parser",     "classifier")
builder.add_edge("classifier", "validator")

builder.add_conditional_edges(
    "validator",
    route_after_validation,
    {
        "no_errors":  "writer",
        "has_errors": "error"
    }
)

builder.add_edge("writer",      END)
builder.add_edge("analyst",     END)
builder.add_edge("not_finance", END)
builder.add_edge("error",       END)

graph = builder.compile()