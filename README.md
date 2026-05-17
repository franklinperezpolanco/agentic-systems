# Agentic SYSTEMS

Colección de proyectos prácticos con patrones de diseño de agentes de IA.
Cada proyecto resuelve un problema real usando LangGraph, LangChain y OpenAI.

## ¿Por qué este repositorio?

Los tutoriales muestran fragmentos de código. Este repositorio trata de mostrar
sistemas  funcionando, aplicando patrones de agentes a problemas
del día a día.

## Patrones cubiertos

| Patrón | Descripción |
|--------|-------------|
| Orchestrator-Workers | Un agente central coordina agentes especializados |
| Tool Use | Funciones Python expuestas como tools para el agente |
| Conditional Routing | El flujo cambia dinámicamente según el resultado |
| Rules first, AI as fallback | Reglas deterministas antes de llamar al LLM |

## Proyectos

### 🧾 Finance Agent
Sistema multi-agente para registro automático de transacciones financieras
personales desde texto libre, CSV, imagen o PDF.

```
projects/finance-agent/
```

**Stack:** LangGraph · LangChain · GPT-4.1-mini · Streamlit  
**Patrones:** Orchestrator-Workers · Tool Use · Conditional Routing

---

*Más proyectos próximamente.*

## Stack general

- [LangGraph](https://github.com/langchain-ai/langgraph) — orquestación de workflows con agentes
- [LangChain](https://github.com/langchain-ai/langchain) — integración con LLMs y tools
- [OpenAI](https://platform.openai.com/docs/models) — modelos de lenguaje
- [Streamlit](https://streamlit.io) — interfaces web para los proyectos

## Estructura del repositorio

    agentic-systems/
    ├── README.md
    ├── patterns/                  # explicación de cada patrón (Próximamente)
    │   ├── orchestrator-workers/
    │   ├── tool-use/
    │   └── routing/
    └── projects/                  # proyectos completos
        └── finance-agent/

## Cómo usar este repositorio

Cada proyecto en `projects/` es independiente y tiene su propio:

- `README.md` con instrucciones de instalación
- `requirements.txt` con dependencias
- `config.example.py` con configuración de ejemplo
- `sample_data/` con datos de prueba

## Autor

Desarrollado en Panamá 🇵🇦  
[LinkedIn](https://linkedin.com/in/franklin-perez-polanco) · [GitHub](https://github.com/franklinperezpolanco)

## Licencia

MIT