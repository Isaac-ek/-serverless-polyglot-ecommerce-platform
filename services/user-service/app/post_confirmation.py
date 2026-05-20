import json
import os
import time

import boto3


TABLE_NAME = os.environ["TABLE_NAME"]
EVENT_BUS_NAME = os.environ["EVENT_BUS_NAME"]
SES_SENDER = os.environ["SES_SENDER"]
USER_POOL_ID = os.environ["USER_POOL_ID"]

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)
events = boto3.client("events")
ses = boto3.client("ses")
cognito = boto3.client("cognito-idp")


def log(level: str, message: str, **fields):
    print(json.dumps({"level": level, "message": message, "service": "post-confirmation", **fields}))


def handler(event, _context):
    request = event["request"]
    attributes = request["userAttributes"]
    user_id = attributes["sub"]
    email = attributes["email"]
    now = int(time.time())

    table.put_item(
        Item={
            "PK": f"USER#{user_id}",
            "SK": "PROFILE",
            "entityType": "UserProfile",
            "email": email,
            "displayName": attributes.get("given_name", ""),
            "createdAt": now,
            "updatedAt": now,
            "version": 1,
            "GSI1PK": "ENTITY#USER",
            "GSI1SK": f"USER#{user_id}",
        }
    )
    cognito.admin_add_user_to_group(UserPoolId=USER_POOL_ID, Username=email, GroupName="customer")
    events.put_events(
        Entries=[
            {
                "Source": "commerce.users",
                "DetailType": "UserRegistered",
                "EventBusName": EVENT_BUS_NAME,
                "Detail": json.dumps(
                    {
                        "userId": user_id,
                        "email": email,
                        "occurredAt": now,
                    }
                ),
            }
        ]
    )
    ses.send_email(
        Source=SES_SENDER,
        Destination={"ToAddresses": [email]},
        Message={
            "Subject": {"Data": "Welcome to the serverless store"},
            "Body": {
                "Text": {
                    "Data": "Your account is ready. Sign in with the hosted UI and start shopping."
                }
            },
        },
    )
    log("INFO", "user confirmed", userId=user_id, email=email)
    return event

