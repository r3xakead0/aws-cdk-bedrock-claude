import json
import os
from typing import Any, Dict

import boto3

bedrock_rt = boto3.client("bedrock-runtime")
MODEL_ID = os.environ.get(
    "MODEL_ID",
    "anthropic.claude-3-5-sonnet-20240620-v1:0",
)
MAX_TOKENS = int(os.environ.get("MAX_TOKENS", "512"))
TEMPERATURE = float(os.environ.get("TEMPERATURE", "0.2"))

def _ok(body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(body),
    }


def _err(code: int, msg: str) -> Dict[str, Any]:
    return {
        "statusCode": code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps({"error": msg}),
    }


def _parse_body(event: Any) -> Dict[str, Any]:
    if isinstance(event, dict):
        body = event.get("body")
        if isinstance(body, str):
            try:
                return json.loads(body or "{}")
            except json.JSONDecodeError as err:
                raise ValueError("Invalid JSON payload.") from err
        if isinstance(body, dict):
            return body
        return event
    return {}


def handler(event, _context):
    try:
        body = _parse_body(event)
    except ValueError as err:
        return _err(400, str(err))

    try:
        prompt = body.get("prompt")
        system = body.get("system", "You are a helpful assistant.")
        if not prompt:
            return _err(400, "Missing 'prompt' in JSON body.")

        payload = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": MAX_TOKENS,
            "temperature": TEMPERATURE,
            "system": system,
            "messages": [
                {"role": "user", "content": [{"type": "text", "text": prompt}]}
            ],
        }

        resp = bedrock_rt.invoke_model(
            modelId=MODEL_ID,
            body=json.dumps(payload),
        )
        data = json.loads(resp["body"].read())

        # Claude 3.x responde con elementos {type:"text", text:"..."} dentro de content.
        text_parts = [
            chunk.get("text", "")
            for chunk in data.get("content", [])
            if chunk.get("type") == "text"
        ]
        answer = "\n".join(part for part in text_parts if part)

        return _ok({"model": MODEL_ID, "answer": answer})
    except Exception as exc:
        return _err(500, f"Internal error: {exc}")
