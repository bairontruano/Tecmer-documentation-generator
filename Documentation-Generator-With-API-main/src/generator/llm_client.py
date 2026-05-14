from __future__ import annotations

import json
import os
from typing import Any

import httpx

from src.analyzer.analysis_result import AnalysisResult
from src.utils.logger import get_logger

logger = get_logger(__name__)

_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
_GEMINI_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{_GEMINI_MODEL}:generateContent"
)


def _serialize_analysis_context(analysis: AnalysisResult) -> dict[str, Any]:
    return {
        "source": analysis.source_label,
        "stack": analysis.stack_hints,
        "dependencies": [
            {"name": dep.name, "version": dep.version, "from": dep.source_file}
            for dep in analysis.dependencies
        ],
        "python_modules": len(analysis.code_modules),
        "endpoints": analysis.endpoint_count,
        "tests": analysis.test_framework_hints,
        "routes": [
            route
            for module in analysis.code_modules
            for route in module.route_endpoints
        ],
    }


def _fallback_descriptions(analysis: AnalysisResult) -> dict[str, str]:
    stack_summary = ", ".join(analysis.stack_hints) or "sin señales claras"
    dependency_total = len(analysis.dependencies)
    return {
        "project_description": (
            "Repositorio analizado automáticamente. "
            f"Tecnologías detectadas: {stack_summary}. "
            f"Incluye {analysis.python_file_count} módulos Python y "
            f"{dependency_total} dependencias declaradas."
        ),
        "technical_rationale": (
            "Se priorizó un análisis estructural (árbol de archivos, dependencias "
            "y patrones de rutas). La narrativa detallada requiere la API de Gemini "
            "o no estuvo disponible durante la generación."
        ),
    }


def _extract_text_from_gemini_payload(payload: dict[str, Any]) -> str | None:
    candidates = payload.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        return None
    first = candidates[0]
    content = first.get("content", {})
    parts = content.get("parts", [])
    if not parts or not isinstance(parts, list):
        return None
    texts: list[str] = []
    for part in parts:
        if isinstance(part, dict) and isinstance(part.get("text"), str):
            texts.append(part["text"])
    if not texts:
        return None
    return "\n".join(texts).strip()


def _parse_json_description_block(raw_text: str) -> dict[str, str] | None:
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    description = data.get("project_description")
    rationale = data.get("technical_rationale")
    if isinstance(description, str) and isinstance(rationale, str):
        return {"project_description": description, "technical_rationale": rationale}
    return None


def _gemini_request_body(prompt: str) -> dict[str, Any]:
    return {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.25,
            "responseMimeType": "application/json",
        },
    }


def _post_gemini(api_key: str, body: dict[str, Any]) -> httpx.Response | None:
    try:
        response = httpx.post(
            _GEMINI_ENDPOINT,
            params={"key": api_key},
            json=body,
            timeout=httpx.Timeout(60.0),
        )
        response.raise_for_status()
        return response
    except httpx.HTTPError:
        logger.exception("Gemini HTTP request failed")
        return None


def _decode_gemini_descriptions(response: httpx.Response) -> dict[str, str] | None:
    try:
        payload = response.json()
    except json.JSONDecodeError:
        logger.exception("Invalid JSON from Gemini response")
        return None
    text_block = _extract_text_from_gemini_payload(payload)
    if text_block is None:
        logger.warning("Gemini response missing textual parts")
        return None
    parsed = _parse_json_description_block(text_block)
    if parsed is None:
        logger.warning("Gemini JSON did not match expected schema")
    return parsed


def _request_gemini_json(api_key: str, prompt: str) -> dict[str, str] | None:
    body = _gemini_request_body(prompt)
    response = _post_gemini(api_key, body)
    if response is None:
        return None
    return _decode_gemini_descriptions(response)


def _build_llm_prompt(analysis: AnalysisResult) -> str:
    context = json.dumps(_serialize_analysis_context(analysis), ensure_ascii=False)
    instructions = (
        "Eres un ingeniero senior. Devuelve SOLO JSON válido con las claves "
        '"project_description" y "technical_rationale" en español. '
        "project_description: máximo 3 frases útiles para un README. "
        "technical_rationale: máximo 4 frases sobre decisiones técnicas probables. "
        "Contexto estructural:\n"
    )
    return f"{instructions}{context}"


def fetch_llm_narratives(analysis: AnalysisResult) -> dict[str, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        logger.info("GEMINI_API_KEY ausente; usando narrativa fallback")
        return _fallback_descriptions(analysis)
    prompt = _build_llm_prompt(analysis)
    parsed = _request_gemini_json(api_key, prompt)
    if parsed is None:
        return _fallback_descriptions(analysis)
    return parsed
