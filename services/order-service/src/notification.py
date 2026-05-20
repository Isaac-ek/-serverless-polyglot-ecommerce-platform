from .common import SES_SENDER, ses, table


def handler(event, _context):
    order_id = event["orderId"]
    order = table.get_item(Key={"PK": f"ORDER#{order_id}", "SK": "ORDER"}).get("Item")
    profile = table.get_item(Key={"PK": f"USER#{order['userId']}", "SK": "PROFILE"}).get("Item", {})
    recipient = profile.get("email")
    if not recipient:
        return {"notified": False, "reason": "missing-email"}

    ses.send_email(
        Source=SES_SENDER,
        Destination={"ToAddresses": [recipient]},
        Message={
            "Subject": {"Data": f"Order {order_id} confirmed"},
            "Body": {
                "Text": {
                    "Data": f"Your order is complete. Total charged: {order['totalAmount']} {order['currency']}."
                }
            },
        },
    )
    return {"notified": True}

