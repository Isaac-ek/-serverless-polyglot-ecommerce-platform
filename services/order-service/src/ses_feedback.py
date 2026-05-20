import json

from .common import table, timestamp


def handler(event, _context):
    for record in event["Records"]:
        message = json.loads(record["Sns"]["Message"])
        feedback_type = message["notificationType"]
        recipients = message.get("bounce", {}).get("bouncedRecipients", []) or message.get("complaint", {}).get("complainedRecipients", [])
        for recipient in recipients:
            email = recipient["emailAddress"]
            table.put_item(
                Item={
                    "PK": f"EMAIL#{email}",
                    "SK": "SUPPRESSION",
                    "entityType": "EmailSuppression",
                    "suppressionType": feedback_type,
                    "createdAt": timestamp(),
                    "GSI1PK": "ENTITY#EMAIL-SUPPRESSION",
                    "GSI1SK": email,
                }
            )
    return {"status": "processed"}

