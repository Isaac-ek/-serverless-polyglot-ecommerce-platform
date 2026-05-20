import json
import uuid
from decimal import Decimal

from .common import correlation_id_from_event, log, publish_event, response, table, timestamp, user_claims


def handler(event, _context):
    correlation_id = correlation_id_from_event(event)
    claims = user_claims(event)
    user_id = claims.get("sub")
    if not user_id:
        return response(401, {"message": "Unauthorized"}, correlation_id)

    payload = json.loads(event.get("body", "{}"))
    items = payload.get("items", [])
    if not items:
        return response(400, {"message": "items are required"}, correlation_id)

    idempotency_key = event.get("headers", {}).get("x-idempotency-key") or str(uuid.uuid4())
    idempotency_pk = f"IDEMPOTENCY#{user_id}#{idempotency_key}"
    existing = table.get_item(Key={"PK": idempotency_pk, "SK": "ORDER"}).get("Item")
    if existing:
        return response(202, {"orderId": existing["orderId"], "message": "Duplicate suppressed"}, correlation_id)

    order_id = str(uuid.uuid4())
    now = timestamp()
    total = sum(Decimal(str(item["unitPrice"])) * int(item["quantity"]) for item in items)
    order = {
        "PK": f"ORDER#{order_id}",
        "SK": "ORDER",
        "entityType": "Order",
        "orderId": order_id,
        "userId": user_id,
        "status": "PENDING",
        "items": items,
        "paymentMethodToken": payload["paymentMethodToken"],
        "shippingAddress": payload.get("shippingAddress", {}),
        "totalAmount": total,
        "currency": "USD",
        "createdAt": now,
        "updatedAt": now,
        "version": 1,
        "GSI1PK": f"USER#{user_id}",
        "GSI1SK": f"ORDER#{now}#{order_id}",
    }
    table.put_item(
        Item=order,
        ConditionExpression="attribute_not_exists(PK) AND attribute_not_exists(SK)",
    )
    table.put_item(
        Item={
            "PK": idempotency_pk,
            "SK": "ORDER",
            "entityType": "Idempotency",
            "orderId": order_id,
            "expiresAt": now + 86400,
        },
        ConditionExpression="attribute_not_exists(PK)",
    )
    publish_event(
        "OrderCreated",
        "commerce.orders",
        {
            "eventId": str(uuid.uuid4()),
            "orderId": order_id,
            "userId": user_id,
            "correlationId": correlation_id,
            "occurredAt": now,
        },
    )
    log("INFO", "order accepted", orderId=order_id, userId=user_id, correlationId=correlation_id)
    return response(202, {"orderId": order_id, "status": "PENDING"}, correlation_id)

