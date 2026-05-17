import os
import re
from dotenv import load_dotenv

load_dotenv()

import streamlit as st
from graph import graph
from config import ACCOUNT_NAMES

st.set_page_config(page_title="Finance Agent Workflow", layout="wide")

# --- sidebar ---
with st.sidebar:
    st.title("Finance Agent")
    st.caption("Workflow multi-agente para registro automático de transacciones financieras")

    source_type = st.radio(
        "Tipo de entrada",
        ["text", "csv", "image", "pdf"],
        format_func=lambda x: {
            "text":  "Texto libre",
            "csv":   "Subir CSV",
            "image": "Subir imagen",
            "pdf":   "Subir PDF"
        }[x]
    )

    st.divider()
    st.markdown("""
                **Puedes:**
                1. Subir archivos con tus transacciones  
                2. Escribir tus transacciones  
                3. Pedir un análisis
                """)

# --- historial de chat ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hola, soy tu asistente de finanzas. Puedes escribir una transacción, pedir un análisis de tus gastos, o subir un CSV, imagen o PDF de tu banco."
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- lógica por tipo de entrada ---
raw_content    = None
source_name    = "manual"
source_account = ""

if source_type == "text":
    source_account = st.selectbox(
        "Cuenta de pago (opcional)",
        options=[""] + ACCOUNT_NAMES,
        index=0,
        format_func=lambda x: "El agente la detecta del texto" if x == "" else x
    )

    if prompt := st.chat_input("Escribe una transacción o pide un análisis..."):
        raw_content = prompt
        source_name = "texto_libre"

elif source_type == "csv":
    st.selectbox(
        "Selecciona la cuenta origen",
        options=ACCOUNT_NAMES,
        index=None,
        placeholder="¿De qué cuenta es este archivo?",
        key="csv_account"
    )
    
    uploaded = st.file_uploader("Sube tu CSV del banco", type=["csv"])

    cuenta = st.session_state.get("csv_account") 
    print(f"[App] cuenta evaluada: '{cuenta}'")

    if uploaded and cuenta is not None and st.button("Procesar CSV"):
        source_account = cuenta
        raw_content = uploaded.read().decode("utf-8")
        source_name = uploaded.name

    elif uploaded and not cuenta:
        st.warning("Selecciona la cuenta origen antes de procesar.")

elif source_type == "image":
    st.selectbox(
        "Selecciona la cuenta origen",
        options=ACCOUNT_NAMES,
        index=None,
        placeholder="¿De qué cuenta es esta imagen?",
        key="image_account"
    )

    uploaded = st.file_uploader("Sube imagen del extracto", type=["png", "jpg", "jpeg"])

    cuenta = st.session_state.get("image_account")
    print(f"[App] image_account evaluada: '{cuenta}'")

    if uploaded and cuenta is not None and st.button("Procesar imagen"):
        source_account = cuenta
        import tempfile
        ext = os.path.splitext(uploaded.name)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as f:
            f.write(uploaded.read())
            raw_content = f.name
        source_name = uploaded.name

    elif uploaded and not cuenta:
        st.warning("Selecciona la cuenta origen antes de procesar.")

elif source_type == "pdf":
    st.selectbox(
        "Selecciona la cuenta origen",
        options=ACCOUNT_NAMES,
        index=None,
        placeholder="¿De qué cuenta es este PDF?",
        key="pdf_account"
    )

    uploaded = st.file_uploader("Sube PDF del extracto", type=["pdf"])

    cuenta = st.session_state.get("pdf_account")
    print(f"[App] pdf_account evaluada: '{cuenta}'")

    if uploaded and cuenta is not None and st.button("Procesar PDF"):
        source_account = cuenta
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as f:
            f.write(uploaded.read())
            raw_content = f.name
        source_name = uploaded.name

    elif uploaded and not cuenta:
        st.warning("Selecciona la cuenta origen antes de procesar.")

# --- ejecutar el grafo cuando hay contenido ---
if raw_content:

    # mostrar mensaje del usuario en el chat
    display_msg = raw_content if source_type == "text" else f"📄 `{source_name}`"
    if source_account:
        display_msg += f" · cuenta: **{source_account}**"

    st.session_state.messages.append({
        "role": "user",
        "content": display_msg
    })
    with st.chat_message("user"):
        st.markdown(display_msg)

    # invocar el grafo
    with st.chat_message("assistant"):
        with st.spinner("Procesando..."):
            result = graph.invoke({
                "raw_input": {
                    "source_type":    source_type,
                    "raw_content":    raw_content,
                    "source_name":    source_name,
                    "source_account": source_account
                },
                "intent":              "",
                "parsed_transactions": [],
                "transactions":        [],
                "validation_errors":   [],
                "saved":               False,
                "response_message":    None
            })

        # --- mostrar resultado ---
        if result.get("saved"):
            txs = result["transactions"]
            st.success(f"✓ {len(txs)} transacción(es) registrada(s)")
            for tx in txs:
                with st.expander(f"{tx['name']} — ${tx['amount']}"):
                    st.json(tx)
            response_text = f"✓ {len(txs)} transacción(es) registrada(s) en finances.csv"

        elif result.get("response_message"):
            st.markdown(result["response_message"])
            response_text = result["response_message"]

        elif result.get("validation_errors"):
            st.error("⚠️ Errores de validación:")
            for err in result["validation_errors"]:
                st.write(f"• {err}")
            response_text = "Se encontraron errores de validación."

        else:
            st.info("No se procesó ninguna transacción.")
            response_text = "No se procesó ninguna transacción."

    # guardar respuesta en historial
    st.session_state.messages.append({
        "role": "assistant",
        "content": response_text
    })