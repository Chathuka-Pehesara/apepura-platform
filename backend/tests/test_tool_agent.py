"""Unit tests for the real tool-calling agent loop (agents/tool_agent.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx

_REPO_ROOT = str(Path(__file__).resolve().parents[2])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from agents.llm_client import LlmConfig  # noqa: E402
from agents.tool_agent import run_tool_calling_agent  # noqa: E402


def test_tool_calling_agent_executes_tools_and_records_plain_actions() -> None:
    cfg = LlmConfig(
        provider="groq",
        base_url="https://api.groq.com/openai/v1",
        api_key="test-key",
        model="qwen/qwen3.8-27b",
    )
    step = {"count": 0}

    def handler(_request: httpx.Request) -> httpx.Response:
        step["count"] += 1
        if step["count"] == 1:
            return httpx.Response(
                200,
                json={
                    "choices": [
                        {
                            "message": {
                                "role": "assistant",
                                "content": "",
                                "tool_calls": [
                                    {
                                        "id": "tc1",
                                        "type": "function",
                                        "function": {
                                            "name": "check_nearby_reports",
                                            "arguments": "{}",
                                        },
                                    },
                                    {
                                        "id": "tc2",
                                        "type": "function",
                                        "function": {
                                            "name": "estimate_urgency",
                                            "arguments": json.dumps(
                                                {
                                                    "sub_category_code": "ROAD_FLOODING",
                                                    "lane_blocked": True,
                                                }
                                            ),
                                        },
                                    },
                                    {
                                        "id": "tc3",
                                        "type": "function",
                                        "function": {
                                            "name": "suggest_responsible_office",
                                            "arguments": json.dumps({"road_class": "A"}),
                                        },
                                    },
                                ],
                            }
                        }
                    ]
                },
            )
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": json.dumps(
                                {
                                    "sub_category_code": "ROAD_FLOODING",
                                    "confidence": 0.92,
                                    "summary": (
                                        "Heavy flooding is blocking traffic on the main road."
                                    ),
                                    "recommended_action": "Place warning signs and inspect drains.",
                                }
                            ),
                        }
                    }
                ]
            },
        )

    def fake_nearby() -> list[dict[str, object]]:
        return [{"id": "1", "reference_code": "R2R-OLD1234", "distance_m": 42.0}]

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        res = run_tool_calling_agent(
            config=cfg,
            scrubbed_text="Flooding blocking the main road near town",
            road_class="A",
            nearby_lookup=fake_nearby,
            http_client=client,
        )

    assert res is not None
    assert step["count"] == 2
    assert res["sub_category_code"] == "ROAD_FLOODING"
    assert res["severity"] == "CRITICAL"
    assert res["ai_summary"] == "Heavy flooding is blocking traffic on the main road."
    assert len(res["agent_actions"]) == 3
    assert "R2R-OLD1234" in res["agent_actions"][0]["outcome"]
    assert res["proposed_authority"]["authority_type"] == "RDA"
