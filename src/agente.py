import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from src.analise import by_category, by_month, by_region, filter_summary, pix_by_month, summarize

load_dotenv()

SYSTEM_PROMPT = (
    "Você é um analista de dados do Data Pilot. Responda sempre em português do Brasil. "
    "Consulte as ferramentas disponíveis antes de fazer qualquer afirmação numérica. "
    "Cite números, períodos e unidades (como R$ e %); nunca invente dados. "
    "Diferencie observação de hipótese e informe limitações quando houver."
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "indicators",
            "description": "Retorna o total de transações, volume total em reais e ticket médio em reais.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "categories",
            "description": "Retorna o volume total em reais agrupado por categoria de consumo.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "months",
            "description": "Retorna o volume em reais e a quantidade de transações por mês (formato AAAA-MM).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "pix_share",
            "description": "Retorna o percentual de transações feitas por Pix em cada mês.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "regions",
            "description": "Retorna o volume total em reais agrupado por região (Norte, Sul, Sudeste, Nordeste, Centro-Oeste).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "filter_metrics",
            "description": "Calcula transações, clientes únicos, volume e ticket médio filtrando por região e/ou período de datas.",
            "parameters": {
                "type": "object",
                "properties": {
                    "regiao": {
                        "type": "string",
                        "description": "Nome da região (ex: Norte, Sul, Sudeste, Nordeste, Centro-Oeste).",
                    },
                    "data_inicio": {
                        "type": "string",
                        "description": "Data inicial no formato AAAA-MM-DD (ex: 2025-01-01).",
                    },
                    "data_fim": {
                        "type": "string",
                        "description": "Data final no formato AAAA-MM-DD (ex: 2025-03-31).",
                    },
                },
            },
        },
    },
]


def ask_agent(df, history):
    """Envia o histórico ao modelo no OpenRouter e executa as ferramentas solicitadas."""
    client = OpenAI(
        api_key=os.environ["OPENROUTER_API_KEY"],
        base_url="https://openrouter.ai/api/v1",
    )
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")

    available_functions = {
        "indicators": lambda: summarize(df),
        "categories": lambda: by_category(df).to_dict(),
        "months": lambda: by_month(df).to_dict(orient="index"),
        "pix_share": lambda: pix_by_month(df).to_dict(),
        "regions": lambda: by_region(df).to_dict(),
        "filter_metrics": lambda **kwargs: filter_summary(df, **kwargs),
    }

    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history]

    for _ in range(5):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
        )
        assistant_message = response.choices[0].message

        if not assistant_message.tool_calls:
            return assistant_message.content or "Não consegui gerar uma resposta."

        messages.append(
            {
                "role": "assistant",
                "content": assistant_message.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments or "{}",
                        },
                    }
                    for tc in assistant_message.tool_calls
                ],
            }
        )

        for tc in assistant_message.tool_calls:
            fn = available_functions.get(tc.function.name)
            args = json.loads(tc.function.arguments or "{}")
            result = fn(**args) if fn else {"erro": f"Ferramenta '{tc.function.name}' não encontrada."}
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )

    return "Limite de chamadas de ferramentas atingido sem resposta final."
