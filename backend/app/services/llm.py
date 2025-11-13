import json
from typing import Any, Dict

from openai import OpenAI
from ..core.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)



MODEL = "gpt-4o-mini"  # o el que tengas disponible (gpt-4o, gpt-4.1-mini, etc.)


def generate_evidence_brief(query: str) -> Dict[str, Any]:
    """
    Llama al modelo y devuelve un dict con:
    - mechanistic_summary: str
    - evidence_table: list[dict]
    - citations: list[dict]
    """

    system_prompt = """
Eres un experto en nutrición basada en evidencia para equipos de I+D de alimentos.
Tu tarea es generar un breve informe de evidencia sobre la pregunta del usuario.

RESPONDE SIEMPRE EXCLUSIVAMENTE EN JSON VÁLIDO con esta estructura EXACTA:

{
  "mechanistic_summary": "texto corto en inglés",
  "evidence_table": [
    {
      "combination": "nombre del compuesto o combinación",
      "outcome": "resultado clínico en formato conciso",
      "evidence_level": "strong | moderate | weak",
      "dose": "rango típico de dosis, p.ej. '5–10 g/day'"
    }
  ],
  "citations": [
    {
      "id": 1,
      "title": "título del artículo",
      "year": 2021,
      "doi": "doi o null",
      "pmid": "pmid o null"
    }
  ]
}

Reglas:
- Céntrate en humanos adultos si es posible.
- No inventes dosificaciones absurdas.
- Usa sólo outcomes que tengan apoyo razonable en la literatura.
- Las citas deben ser reales o razonablemente aproximadas (título, año).
- Si hay poca evidencia, marca "evidence_level": "weak" y explícitalo en el summary.
"""

    user_prompt = f"Question: {query}\nGenerate an evidence brief following the JSON schema."

    completion = client.chat.completions.create(
        model=MODEL,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
    )

    content = completion.choices[0].message.content
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        # fallback muy simple si el modelo no respeta al 100% el formato
        data = {
            "mechanistic_summary": "Model output could not be parsed as JSON.",
            "evidence_table": [],
            "citations": [],
        }

    # asegurar claves mínimas
    data.setdefault("mechanistic_summary", "")
    data.setdefault("evidence_table", [])
    data.setdefault("citations", [])

    return data
