# Finance Agent

Sistema multi-agente para registro automático de transacciones financieras personales.
Procesa transacciones desde múltiples fuentes (texto libre, CSV, imagen, PDF) usando
agentes de IA especializados para parsear, clasificar y categorizar cada movimiento,
guardándolas en un archivo CSV personal.

## Patrones de agentes utilizados

- **Orchestrator-Workers** — `graph.py` coordina todos los nodos del workflow
- **Tool Use** — `csv_tools.py` expone funciones Python como tools con `@tool` de LangChain
- **Conditional Routing** — bifurcaciones dinámicas con `add_conditional_edges` de LangGraph
- **Rules first, AI as fallback** — reglas deterministas se evalúan antes de llamar al LLM

## Stack

- [LangGraph](https://github.com/langchain-ai/langgraph) — orquestación del workflow
- [LangChain](https://github.com/langchain-ai/langchain) — integración con LLMs y tools
- [OpenAI GPT-4.1-mini](https://platform.openai.com/docs/models) — modelo de lenguaje
- [Streamlit](https://streamlit.io) — interfaz web

## Arquitectura del workflow

    Entrada (texto / CSV / imagen / PDF)
        ↓
    Guardian Agent     → detecta intención: TRANSACCION / ANALISIS / OTRO
        ↓
    Sentinel Node      → enmascara números de tarjeta antes del LLM
        ↓
    Parser Agent       → extrae transacciones crudas de cualquier formato
        ↓
    Classifier Agent   → clasifica tipo, categoría y cuenta (reglas + LLM)
        ↓
    Validator Node     → valida campos, cuentas y duplicados
        ↓
    Writer Node        → guarda en finances.csv

## Estructura del proyecto

    finance-agent/
    ├── agents/
    │   ├── analyst_agent.py
    │   ├── classifier_agent.py
    │   ├── guardian_agent.py
    │   └── parser_agent.py
    ├── nodes/
    │   ├── sentinel_node.py
    │   ├── validator_node.py
    │   └── writer_node.py
    ├── tools/
    │   └── csv_tools.py
    ├── sample_data/
    │   ├── superbanco_transactions.csv
    │   ├── Estado de Cuenta - Tarjeta de Crédito.pdf
    │   └── Texto_libre.txt
    ├── state.py
    ├── graph.py
    ├── app.py
    ├── main.py
    ├── config.example.py
    ├── requirements.txt
    ├── .env.example
    └── .gitignore
## Setup

### 1. Clona el repositorio
```bash
git clone https://github.com/franklinperezpolanco/agentic-systems.git
cd agentic-systems/projects/finance-agent-workflow
```

### 2. Crea el entorno virtual e instala dependencias
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
```

### 3. Configura las variables de entorno
```bash
cp .env.example .env
```
Edita `.env` y agrega tu API key de OpenAI:

### 4. Configura tus cuentas
```bash
cp config.example.py config.py
```
Edita `config.py` con tus cuentas reales y reglas de transferencia.

### 5. Corre la aplicación
```bash
streamlit run projects/finance-agent-workflow/app.py
```

## Configuración de cuentas

El archivo `config.py` define tus cuentas y las reglas de transferencia automática.
El archivo `config.example.py` incluye cuentas de ejemplo listas para probar:

```python
ACCOUNTS = [
    {
        "name": "SuperBanco",          # cuenta de ahorros
        "aliases": ["savings", "ahorros"]
    },
    {
        "name": "Tarjeta de Credito",  # tarjeta de crédito
        "aliases": ["visa", "mastercard"]
    },
    {
        "name": "Caja",                # efectivo
        "aliases": ["cash", "efectivo", "retiro"]
    },
]

# las transferencias se registran como dos filas en el CSV
# Amount negativo en cuenta origen, positivo en cuenta destino
TRANSFER_RULES = [
    {
        "keywords": ["pago tarjeta", "credit card payment"],
        "from_account": "SuperBanco",
        "to_account": "Tarjeta de Credito"
    },
    {
        "keywords": ["retiro cajero", "atm withdrawal"],
        "from_account": "SuperBanco",
        "to_account": "Caja"
    },
]
```

## Fuentes de entrada soportadas

| Tipo | Descripción | Ejemplo |
|------|-------------|---------|
| Texto libre | Describe la transacción en lenguaje natural | "Pagué $85 en el super con la Visa" |
| CSV | Extracto del banco en formato CSV | `superbanco_transactions.csv` |
| Imagen | Foto o captura del estado de cuenta | `.png`, `.jpg` |
| PDF | Estado de cuenta en PDF | `Estado de Cuenta.pdf` |

## Formato del CSV generado
fecha,Type,Name,Account,CategoryMain,CategorySub,Amount,Description

## Datos de prueba

La carpeta `sample_data/` contiene archivos ficticios para probar el sistema
sin necesidad de usar datos reales:

- `superbanco_transactions.csv` — transacciones de cuenta de ahorros
- `Estado de Cuenta - Tarjeta de Crédito.pdf` — estado de cuenta en PDF
- `Texto_libre.txt` — ejemplos de texto libre para la interfaz de chat

## Licencia

MIT
