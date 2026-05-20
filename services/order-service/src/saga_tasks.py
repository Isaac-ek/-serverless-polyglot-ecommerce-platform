from decimal import Decimal

from botocore.exceptions import ClientError

from .common import log, publish_event, table, timestamp


def validate_order_handler(event, _context):
    order_id = event["orderId"]
    response = table.get_item(Key={"PK": f"ORDER#{order_id}", "SK": "ORDER"})
    order = response.get("Item")
    if not order or not order.get("items"):
        raise ValueError("Order not found or empty")
    return {"validated": True, "itemCount": len(order["items"])}


def reserve_inventory_handler(event, _context):
    order_id = event["orderId"]
    order = table.get_item(Key={"PK": f"ORDER#{order_id}", "SK": "ORDER"}).get("Item")
    for item in order["items"]:
        inventory_key = {"PK": "PRODUCT", "SK": f"SKU#{item['sku']}"}
        product = table.get_item(Key=inventory_key).get("Item")
        if not product or int(product["inventory"]) < int(item["quantity"]):
            raise ValueError(f"Insufficient inventory for {item['sku']}")
        table.update_item(
            Key=inventory_key,
            UpdateExpression="SET inventory = inventory - :qty, version = version + :one, updatedAt = :updatedAt",
            ConditionExpression="inventory >= :qty",
            ExpressionAttributeValues={
                ":qty": int(item["quantity"]),
                ":one": 1,
                ":updatedAt": timestamp(),
            },
        )
    publish_event(
        "InventoryReserved",
        "commerce.inventory",
        {
            "orderId": order_id,
            "eventId": f"reserve-{order_id}",
            "occurredAt": timestamp(),
        },
    )
    return {"reserved": True}


def process_payment_handler(event, _context):
    order = table.get_item(Key={"PK": f"ORDER#{event['orderId']}", "SK": "ORDER"}).get("Item")
    token = order["paymentMethodToken"]
    total_amount = Decimal(str(order["totalAmount"]))
    if token == "tok_fail" or total_amount > Decimal("250.00"):
        publish_event(
            "PaymentFailed",
            "commerce.payments",
            {
                "orderId": event["orderId"],
                "eventId": f"payment-failed-{event['orderId']}",
                "reason": "payment_declined",
                "occurredAt": timestamp(),
            },
        )
        raise RuntimeError("Payment failed")
    return {"paymentStatus": "AUTHORIZED", "gatewayReference": f"demo-{event['orderId']}"}


def confirm_order_handler(event, _context):
    order_id = event["orderId"]
    now = timestamp()
    table.update_item(
        Key={"PK": f"ORDER#{order_id}", "SK": "ORDER"},
        UpdateExpression="SET #status = :status, updatedAt = :updatedAt, version = version + :one",
        ExpressionAttributeNames={"#status": "status"},
        ExpressionAttributeValues={":status": "COMPLETED", ":updatedAt": now, ":one": 1},
    )
    publish_event(
        "OrderCompleted",
        "commerce.orders",
        {
            "orderId": order_id,
            "eventId": f"complete-{order_id}",
            "occurredAt": now,
        },
    )
    return {"status": "COMPLETED"}


def release_inventory_handler(event, _context):
    order_id = event["orderId"]
    order = table.get_item(Key={"PK": f"ORDER#{order_id}", "SK": "ORDER"}).get("Item")
    for item in order["items"]:
        table.update_item(
            Key={"PK": "PRODUCT", "SK": f"SKU#{item['sku']}"},
            UpdateExpression="SET inventory = inventory + :qty, updatedAt = :updatedAt, version = version + :one",
            ExpressionAttributeValues={
                ":qty": int(item["quantity"]),
                ":updatedAt": timestamp(),
                ":one": 1,
            },
        )
    table.update_item(
        Key={"PK": f"ORDER#{order_id}", "SK": "ORDER"},
        UpdateExpression="SET #status = :status, updatedAt = :updatedAt, version = version + :one",
        ExpressionAttributeNames={"#status": "status"},
        ExpressionAttributeValues={
            ":status": "CANCELLED_PAYMENT",
            ":updatedAt": timestamp(),
            ":one": 1,
        },
    )
    publish_event(
        "PaymentFailed",
        "commerce.orders",
        {
            "orderId": order_id,
            "eventId": f"rollback-{order_id}",
            "reason": "inventory_released",
            "occurredAt": timestamp(),
        },
    )
    log("INFO", "inventory released", orderId=order_id)
    return {"rolledBack": True}

