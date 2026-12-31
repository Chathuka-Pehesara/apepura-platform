"""Unit tests for unified LLM client adapter (Ollama, Gemini, Groq, OpenRouter)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import httpx

_REPO_ROOT = str(Path(__file__).resolve().parents[2])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from agents.llm_client import classify_with_llm, resolve_llm_config  # noqa: E402


def test_resolve_llm_config_disabled_returns_none() -> None:
    cfg = SimpleNamespace(ai_enabled=False, llm_provider="ollama")
    assert resolve_llm_config(cfg) is None


def test_resolve_llm_config_supports_ollama_and_gemini() -> None:
    ollama_cfg = resolve_llm_config(
        SimpleNamespace(
            ai_enabled=True,
            llm_provider="ollama",
            ollama_base_url="http://localhost:11434/v1/",
            ollama_model="qwen2.5:7b",
        )
    )
    assert ollama_cfg is not None
    assert ollama_cfg.provider == "ollama"
    assert ollama_cfg.base_url == "http://localhost:11434/v1"

    gemini_missing_key = resolve_llm_config(
        SimpleNamespace(
            ai_enabled=True,
            llm_provider="gemini",
            gemini_api_key="",
            gemini_model="gemini-2.0-flash",
        )
    )
    assert gemini_missing_key is None

    gemini_cfg = resolve_llm_config(
        SimpleNamespace(
            ai_enabled=True,
            llm_provider="gemini",
            gemini_api_key="test-key",
            gemini_model="gemini-2.0-flash",
        )
    )
    assert gemini_cfg is not None
    assert gemini_cfg.provider == "gemini"
    assert gemini_cfg.api_key == "test-key"


def test_classify_with_llm_parses_fenced_json_and_validates_category() -> None:
    cfg = resolve_llm_config(
        SimpleNamespace(
            ai_enabled=True,
            llm_provider="ollama",
            ollama_base_url="http://localhost:11434/v1",
            ollama_model="qwen2.5:7b",
        )
    )
    assert cfg is not None

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith("/chat/completions")
        body = {
            "choices": [
                {
                    "message": {
                        "content": (
                            '```json\n{"sub_category_code": "ROAD_POTHOLE", '
                            '"confidence": 0.94, "lane_blocked": true}\n```'
                        )
                    }
                }
            ]
        }
        return httpx.Response(200, text=json.dumps(body))

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = classify_with_llm(
            config=cfg,
            scrubbed_text="Big pothole blocking left lane near school",
            http_client=client,
        )
    assert result is not None
    assert result["sub_category_code"] == "ROAD_POTHOLE"
    assert result["confidence"] == 0.94
    assert result["lane_blocked"] is True
    assert result["provider"] == "ollama"


def test_classify_with_llm_returns_none_on_invalid_category_or_http_error() -> None:
    cfg = resolve_llm_config(
        SimpleNamespace(
            ai_enabled=True,
            llm_provider="groq",
            groq_api_key="g-key",
            groq_model="llama-3.1-8b-instant",
        )
    )
    assert cfg is not None

    def bad_cat(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": '{"sub_category_code": "UNKNOWN_CAT"}'}}]},
        )

    with httpx.Client(transport=httpx.MockTransport(bad_cat)) as client:
        assert classify_with_llm(config=cfg, scrubbed_text="test", http_client=client) is None

    def server_err(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="boom")

    with httpx.Client(transport=httpx.MockTransport(server_err)) as client:
        assert classify_with_llm(config=cfg, scrubbed_text="test", http_client=client) is None


def test_analyze_image_with_llm_and_prod_settings_guard() -> None:
    from agents.llm_client import analyze_image_with_llm

    from app.core.config import Settings, validate_production_settings

    cfg = resolve_llm_config(
        SimpleNamespace(
            ai_enabled=True,
            llm_provider="gemini",
            gemini_api_key="test-key",
            gemini_model="gemini-2.0-flash",
        )
    )
    assert cfg is not None

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode("utf-8"))
        user_parts = body["messages"][1]["content"]
        assert any(part["type"] == "image_url" for part in user_parts)
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": (
                                '{"sub_category_code": "ROAD_FLOODING", '
                                '"confidence": 0.91, "severity_hint": "HIGH", '
                                '"summary": "Deep standing water covering the road."}'
                            )
                        }
                    }
                ]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        res = analyze_image_with_llm(
            config=cfg, image_bytes=b"\xff\xd8\xff", content_type="image/jpeg", http_client=client
        )
    assert res is not None
    assert res["sub_category_code"] == "ROAD_FLOODING"
    assert res["severity_hint"] == "HIGH"

    issues = validate_production_settings(
        Settings(
            environment="production",
            jwt_secret_key="short",
            cors_allowed_origins="*",
            supabase_url="",
            supabase_service_role_key="",
        )
    )
    assert len(issues) == 3


def test_draft_authority_letter_with_llm() -> None:
    from agents.llm_client import draft_authority_letter_with_llm

    cfg = resolve_llm_config(
        SimpleNamespace(
            ai_enabled=True,
            llm_provider="groq",
            groq_api_key="test-key",
            groq_model="qwen/qwen3.8-27b",
        )
    )
    assert cfg is not None

    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "subject": "Request for Inspection: Flooding (R2R-6A23B30)",
                                    "body": (
                                        "Dear Director,\n\n"
                                        "We write to request urgent inspection of road flooding."
                                    ),
                                }
                            )
                        }
                    }
                ]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        letter = draft_authority_letter_with_llm(
            config=cfg,
            reference_code="R2R-6A23B30",
            recipient_authority="Provincial Road Development Authority",
            severity="HIGH",
            issue_summary="A neighbor reports road flooding.",
            coordinates="6.91500, 79.94320",
            evidence_count=1,
            http_client=client,
        )
    assert letter is not None
    assert "R2R-6A23B30" in letter["subject"]
    assert "Dear Director" in letter["body"]
