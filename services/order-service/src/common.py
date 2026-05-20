import json
import os
import time
import uuid
from decimal import Decimal
from typing import Any

import boto3


TABLE_NAME = os.environ.get("TABLE_NAME", "local-commerce")
EVENT_BUS_NAME = os.environ.get("EVENT_BUS_NAME", "local-bus")
SES_SENDER = os.environ.get("SES_SENDER", "noreply@example.com")

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)
events_client = boto3.client("events")
ses = boto3.client("ses")


def decimal_default(value: Any):
    if isinstance(value, Decimal):
        return float(value)
    raise TypeError()


def log(level: str, message: str, **fields: Any) -> None:
    print(json.dumps({"level": level, "message": message, "service": "order-service", **fields}, default=decimal_default))


def response(status_code: int, body: dict[str, Any], correlation_id: str) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "x-correlation-id": correlation_id,
        },
        "body": json.dumps(body, default=decimal_default),
    }


def correlation_id_from_event(event: dict[str, Any]) -> str:
    return event.get("headers", {}).get("x-correlation-id") or str(uuid.uuid4())


def user_claims(event: dict[str, Any]) -> dict[str, Any]:
    request_context = event.get("requestContext", {})
    authorizer = request_context.get("authorizer", {})
    return authorizer.get("claims") or authorizer.get("jwt", {}).get("claims", {}) or {}


def publish_event(detail_type: str, source: str, detail: dict[str, Any]) -> None:
    events_client.put_events(
        Entries=[
            {
                "Source": source,
                "DetailType": detail_type,
                "EventBusName": EVENT_BUS_NAME,
                "Detail": json.dumps(detail),
            }
        ]
    )


def timestamp() -> int:
    return int(time.time())
