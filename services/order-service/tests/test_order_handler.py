import json
from decimal import Decimal

from src import order_api


class FakeTable:
    def __init__(self, existing=None):
        self.existing = existing or {}
        self.put_calls = []

    def get_item(self, Key):
        item = self.existing.get((Key["PK"], Key["SK"]))
        return {"Item": item} if item else {}

    def put_item(self, **kwargs):
        self.put_calls.append(kwargs)
        item = kwargs["Item"]
        self.existing[(item["PK"], item["SK"])] = item
        return {"ResponseMetadata": {"HTTPStatusCode": 200}}


def base_event(body, user_id="user-123", headers=None):
    return {
        "body": json.dumps(body),
        "headers": headers or {"x-idempotency-key": "idem-1", "x-correlation-id": "corr-1"},
        "requestContext": {
            "authorizer": {
                "claims": {
                    "sub": user_id,
                    "email": "customer@example.com",
                }
            }
        },
    }


def test_order_handler_creates_order_and_event(monkeypatch):
    fake_table = FakeTable()
    published = []

    monkeypatch.setattr(order_api, "table", fake_table)
    monkeypatch.setattr(order_api, "publish_event", lambda detail_type, source, detail: published.append((detail_type, source, detail)))
    monkeypatch.setattr(order_api, "timestamp", lambda: 1760000000)

    response = order_api.handler(
        base_event(
            {
                "paymentMethodToken": "tok_approved",
                "items": [{"sku": "SKU-1001", "quantity": 2, "unitPrice": 12.99, "productName": "Mug"}],
            }
        ),
        None,
    )

    payload = json.loads(response["body"])
    assert response["statusCode"] == 202
    assert payload["status"] == "PENDING"
    assert len(fake_table.put_calls) == 2
    created_order = fake_table.put_calls[0]["Item"]
    assert created_order["totalAmount"] == Decimal("25.98")
    assert published[0][0] == "OrderCreated"


def test_order_handler_suppresses_duplicate(monkeypatch):
    fake_table = FakeTable(
        existing={
            ("IDEMPOTENCY#user-123#idem-1", "ORDER"): {
                "PK": "IDEMPOTENCY#user-123#idem-1",
                "SK": "ORDER",
                "orderId": "existing-order",
            }
        }
    )
    monkeypatch.setattr(order_api, "table", fake_table)

    response = order_api.handler(
        base_event(
            {
                "paymentMethodToken": "tok_approved",
                "items": [{"sku": "SKU-1001", "quantity": 1, "unitPrice": 12.99}],
            }
        ),
        None,
    )

    payload = json.loads(response["body"])
    assert response["statusCode"] == 202
    assert payload["orderId"] == "existing-order"
    assert payload["message"] == "Duplicate suppressed"
    assert fake_table.put_calls == []


def test_order_handler_requires_authenticated_user():
    response = order_api.handler(
        {
            "body": json.dumps({"items": [{"sku": "SKU-1001", "quantity": 1, "unitPrice": 12.99}], "paymentMethodToken": "tok"}),
            "headers": {},
            "requestContext": {"authorizer": {"claims": {}}},
        },
        None,
    )
    assert response["statusCode"] == 401

