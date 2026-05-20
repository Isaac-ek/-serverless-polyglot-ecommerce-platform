import json
import os
import re

import boto3
from botocore.exceptions import ClientError

from .common import log, table, timestamp


sfn = boto3.client("stepfunctions")
STATE_MACHINE_ARN = os.environ["STATE_MACHINE_ARN"]


def handler(event, _context):
    failures = []
    for record in event["Records"]:
        try:
            body = json.loads(record["body"])
            detail = json.loads(body["detail"])
            event_id = detail["eventId"]
            table.put_item(
                Item={
                    "PK": f"EVENT#{event_id}",
                    "SK": "PROCESSED",
                    "entityType": "ProcessedEvent",
                    "processedAt": timestamp(),
                    "expiresAt": timestamp() + 604800,
                },
                ConditionExpression="attribute_not_exists(PK)",
            )
            execution_name = re.sub(r"[^A-Za-z0-9-_]", "-", f"{detail['orderId']}-{event_id}")[:80]
            sfn.start_execution(
                stateMachineArn=STATE_MACHINE_ARN,
                name=execution_name,
                input=json.dumps(detail),
            )
            log("INFO", "workflow started", orderId=detail["orderId"], eventId=event_id)
        except ClientError as error:
            code = error.response["Error"]["Code"]
            if code == "ConditionalCheckFailedException":
                log("INFO", "duplicate event suppressed", messageId=record["messageId"])
                continue
            failures.append({"itemIdentifier": record["messageId"]})
        except Exception as error:
            log("ERROR", "order consumer failed", error=str(error), messageId=record["messageId"])
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}

