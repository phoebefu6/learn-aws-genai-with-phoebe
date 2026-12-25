"""Booking function: check the request, save the slot once. The short version of the one in the serverless course."""
import base64
import json
import os
import uuid
from datetime import datetime

import boto3
from boto3.dynamodb.conditions import Attr

CLINICS = ["Harbour Street", "Mill Lane", "Orchard Road", "Station View"]
table = boto3.resource("dynamodb").Table(os.environ["TABLE"])


def reply(status, text):
    return {"statusCode": status, "headers": {"content-type": "application/json"}, "body": json.dumps({"text": text})}


def lambda_handler(event, context):
    patient = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
    try:
        text = event.get("body") or ""
        booking = json.loads(base64.b64decode(text).decode() if event.get("isBase64Encoded") else text)
        clinic, slot = booking["clinic"], booking["slot"]
        datetime.strptime(slot, "%Y-%m-%dT%H:%M")
    except (KeyError, TypeError, ValueError):
        return reply(400, "Send a clinic, and a slot like 2027-01-12T09:40.")
    if clinic not in CLINICS:
        return reply(400, "Choose one of our clinics.")
    row = {"clinic": clinic, "slot": slot, "patient": patient, "booking_id": uuid.uuid4().hex[:8]}
    try:
        table.put_item(Item=row, ConditionExpression=Attr("slot").not_exists())
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        return reply(409, "This time is not free. Please choose another one.")
    print(json.dumps({"request_id": context.aws_request_id, "outcome": "booked", "booking_id": row["booking_id"]}))
    return reply(200, f"Booked: {clinic}, {slot.replace('T', ' ')}.")
