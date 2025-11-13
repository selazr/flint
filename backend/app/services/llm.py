import json
from typing import Any, Dict, List

from openai import OpenAI
from ..core.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)



MODEL = "gpt-4o-mini"  # o el que tengas disponible (gpt-4o, gpt-4.1-mini, etc.)


# Outcomes clínicos permitidos en la tabla de evidencia. Estos valores se
# emplean tanto para guiar al modelo (vía prompt) como para filtrar la salida
# en caso de que el modelo se desvíe del formato requerido.
ACCEPTED_OUTCOMES: List[str] = [
    "Glucose control",
    "Insulin sensitivity",
    "Gut microbiota diversity",
    "Inflammation biomarkers",
    "Cognitive performance",
    "Stress resilience",
    "Muscle recovery",
    "Lipid profile",
    "Cardiometabolic health",
    "Satiety regulation",
]


def generate_evidence_brief(query: str) -> Dict[str, Any]:
    """
    Llama al modelo y devuelve un dict con:
    - mechanistic_summary: str
    - evidence_table: list[dict]
    - citations: list[dict]
    """

    outcomes_list = " | ".join(ACCEPTED_OUTCOMES)

    system_prompt = f"""
Eres un experto en nutrición basada en evidencia que redacta para equipos de I+D de alimentos.
Debes entregar un informe breve siguiendo plantillas científicas estándar.

Plantilla a respetar (siempre responder en JSON válido con las claves indicadas):

{{
  "mechanistic_summary": "Resumen mecanístico en inglés organizado en 2–3 frases que sigan el formato: (1) Contexto fisiológico, (2) Evidencia humana, (3) Consideraciones de desarrollo.",
  "evidence_table": [
    {{
      "combination": "Nombre específico del compuesto o formulación evaluada en estudios humanos",
      "outcome": "Uno de estos outcomes aceptados: {outcomes_list}",
      "evidence_level": "strong | moderate | weak" (determinado según robustez y calidad de estudios humanos),
      "dose": "Intervalo de dosis típico en unidades científicas estandarizadas (por ejemplo, '5-10 g/day')"
    }}
  ],
  "citations": [
    {{
      "id": Número correlativo empezando en 1,
      "title": "Título realista del artículo en inglés",
      "year": Año de publicación,
      "doi": "doi válido o null si no aplica",
      "pmid": "PMID válido o null si no aplica"
    }}
  ]
}}

Reglas estrictas:
- Responde EXCLUSIVAMENTE en JSON válido.
- Limita cada "outcome" a la lista de outcomes aceptados ({outcomes_list}).
- Prioriza evidencia en humanos adultos; identifica claramente si la evidencia es limitada (usa "weak" cuando corresponda y menciónalo en el resumen mecanístico).
- No inventes dosis exageradas ni imposibles; usa magnitudes realistas basadas en la literatura.
- Las citas deben corresponder a estudios verosímiles (ensayos controlados, metaanálisis, etc.) y coincidir con los datos de la tabla.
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

    data["evidence_table"] = [
        {
            "combination": str(row.get("combination", "")).strip(),
            "outcome": row.get("outcome", ""),
            "evidence_level": row.get("evidence_level", ""),
            "dose": row.get("dose", ""),
        }
        for row in data.get("evidence_table", [])
        if isinstance(row, dict) and row.get("outcome") in ACCEPTED_OUTCOMES
    ]

    return data
