import json

from src.common import response


def test_response_contains_correlation_id():
    payload = response(200, {"ok": True}, "corr-123")
    assert payload["statusCode"] == 200
    assert payload["headers"]["x-correlation-id"] == "corr-123"
    assert json.loads(payload["body"])["ok"] is True

