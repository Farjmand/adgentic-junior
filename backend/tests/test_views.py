"""Tests for campaigns URL routing and API views."""

import json
from unittest.mock import patch

import pytest


class TestRouting:
    def test_root_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200


class TestGenerateView:
    def test_missing_prompt_returns_400(self, client):
        response = client.post(
            "/api/generate/",
            content_type="application/json",
            data=json.dumps({}),
        )
        assert response.status_code == 400
        assert json.loads(response.content)["error"] == "prompt required"

    def test_empty_prompt_returns_400(self, client):
        response = client.post(
            "/api/generate/",
            content_type="application/json",
            data=json.dumps({"prompt": ""}),
        )
        assert response.status_code == 400
        assert json.loads(response.content)["error"] == "prompt required"

    def test_valid_prompt_returns_report(self, client):
        with patch("campaigns.views.SupervisorAgent") as MockAgent:
            MockAgent.return_value.run.return_value = "# Campaign Report\nsome content"
            response = client.post(
                "/api/generate/",
                content_type="application/json",
                data=json.dumps({"prompt": "Nike shoes"}),
            )
        assert response.status_code == 200
        body = json.loads(response.content)
        assert "report" in body
        assert body["report"] == "# Campaign Report\nsome content"

    def test_pipeline_error_returns_500(self, client):
        with patch("campaigns.views.SupervisorAgent") as MockAgent:
            MockAgent.return_value.run.side_effect = RuntimeError("pipeline failed")
            response = client.post(
                "/api/generate/",
                content_type="application/json",
                data=json.dumps({"prompt": "Nike shoes"}),
            )
        assert response.status_code == 500
        body = json.loads(response.content)
        assert "error" in body
