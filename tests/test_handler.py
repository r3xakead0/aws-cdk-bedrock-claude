import importlib
import io
import json
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.modules.setdefault("boto3", MagicMock())

index = importlib.import_module("lambda.chat.index")

class TestLambdaHandler(unittest.TestCase):
    def setUp(self) -> None:
        patcher = patch("lambda.chat.index.bedrock_rt")
        self.addCleanup(patcher.stop)
        self.mock_bedrock = patcher.start()

    def _build_event(self, body):
        if isinstance(body, (dict, list)):
            body = json.dumps(body)
        return {"body": body}

    def _mock_stream_response(self, payload):
        stream = io.BytesIO(json.dumps(payload).encode("utf-8"))
        return {"body": stream}

    def test_handler_returns_answer(self):
        payload = {
            "content": [
                {"type": "text", "text": "Hola"},
                {"type": "text", "text": "Claude"},
                {"type": "metadata", "text": "ignore me"},
            ]
        }
        self.mock_bedrock.invoke_model.return_value = self._mock_stream_response(payload)

        event = self._build_event({"prompt": "Hola?", "system": "Test system"})

        response = index.handler(event, None)

        self.assertEqual(response["statusCode"], 200)
        data = json.loads(response["body"])
        self.assertEqual(data["answer"], "Hola\nClaude")
        self.assertEqual(data["model"], index.MODEL_ID)
        self.mock_bedrock.invoke_model.assert_called_once()

    def test_handler_missing_prompt(self):
        response = index.handler(self._build_event({"system": "No prompt"}), None)
        self.assertEqual(response["statusCode"], 400)
        data = json.loads(response["body"])
        self.assertIn("Missing 'prompt'", data["error"])

    def test_handler_invalid_json(self):
        response = index.handler(self._build_event("{invalid json"), None)
        self.assertEqual(response["statusCode"], 400)
        data = json.loads(response["body"])
        self.assertEqual(data["error"], "Invalid JSON payload.")

    def test_handler_internal_error(self):
        self.mock_bedrock.invoke_model.side_effect = Exception("Boom")
        response = index.handler(self._build_event({"prompt": "Hola"}), None)
        self.assertEqual(response["statusCode"], 500)
        data = json.loads(response["body"])
        self.assertIn("Internal error", data["error"])
        self.assertIn("Boom", data["error"])


if __name__ == "__main__":
    unittest.main()
