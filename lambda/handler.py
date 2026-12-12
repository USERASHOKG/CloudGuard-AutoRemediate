import json


def handler(event, context):
    """EventBridge entry point; production code would call the scanner and policy engine."""
    return {"statusCode": 202, "body": json.dumps({"accepted": True, "source": event.get("source", "unknown")})}
