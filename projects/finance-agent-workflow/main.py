
import os
from dotenv import load_dotenv

load_dotenv()

from graph import graph


def run(source_type: str, raw_content: str, source_name: str = "", source_account: str = ""):
    result = graph.invoke({
        "raw_input": {
            "source_type": source_type,
            "raw_content": raw_content,
            "source_name": source_name,
            "source_account": source_account
        },
        "intent":              "",
        "parsed_transactions": [],
        "transactions":        [],
        "validation_errors":   [],
        "saved":               False,
        "response_message":    None
    })

    if result.get("saved"):
        total = len(result["transactions"])
        print(f"✓ {total} transacción(es) guardadas en finances.csv")

    elif result.get("response_message"):
        print(f"\n{result['response_message']}")

    else:
        print("No se procesó ninguna transacción.")

    
     # diagnóstico temporal
    print(f"parsed_transactions: {result.get('parsed_transactions')}")
    print(f"transactions:        {result.get('transactions')}")
    print(f"validation_errors:   {result.get('validation_errors')}")
    print(f"saved:               {result.get('saved')}")

    return result


# --- ejemplos de uso ---
if __name__ == "__main__":


    
        # texto libre — transacción
    run(
        source_type="text",
        raw_content="compré en efectivo de mi cartera baldosas por 200$ en cochez",
        source_name="manual",
        source_account=""
    )
    


"""
    # archivo CSV del banco
    with open("banco_general.csv", encoding="utf-8") as f:
         content = f.read()
    run(
         source_type="csv",
         raw_content=content,
        source_name="banco_general.csv"
     )

    # texto libre — análisis
    run(
         source_type="text",
         raw_content="analiza mis gastos de este mes",
         source_name="manual"
     )

    # texto libre — otro
    run(
         source_type="text",
         raw_content="cuanto es 2 + 2",
         source_name="manual"
    )


"""