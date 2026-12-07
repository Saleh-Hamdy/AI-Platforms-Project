"""Offline HTTP contract tests; no model download or real inference."""
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import main, config


class FakeModel:
    def __init__(self):
        self.calls = []
        self.resets = 0
        self.closed = False

    def reset(self):
        self.resets += 1

    def create_chat_completion(self, **kwargs):
        self.calls.append(kwargs)
        return {"choices": [{"message": {"content": "Test answer"}}]}

    def close(self):
        self.closed = True


class APITests(unittest.TestCase):
    def test_contract(self):
        model = FakeModel()
        with patch.object(main, "load_model", return_value=model) as load:
            with TestClient(main.app) as client:
                self.assertEqual(client.get("/health").json(), {
                    "status": "ok", "model": config.HF_REPO_ID,
                    "base_model": config.BASE_MODEL, "quantization": "Q4_K_M"})
                self.assertEqual(client.get("/docs").status_code, 200)
                response = client.post("/chat", json={"question": "Mars?"})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["answer"], "Test answer")
                self.assertGreaterEqual(response.json()["latency_ms"], 0)
                self.assertEqual(model.calls[0]["max_tokens"], 256)
                self.assertEqual(model.calls[0]["temperature"], 0.7)
                response = client.post("/chat", json={"question": "AI?", "max_new_tokens": 512, "temperature": 0, "seed": 42})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(model.calls[1]["messages"], [
                    {"role": "system", "content": config.SYSTEM_PROMPT},
                    {"role": "user", "content": "AI?"}])
                self.assertEqual(model.calls[1]["seed"], 42)
                self.assertEqual(model.calls[1]["max_tokens"], 512)
                self.assertEqual(model.calls[1]["temperature"], 0)
                for body in [{}, {"question": ""}, {"question": "  "},
                             {"question": "x" * 2001}, {"question": 42},
                             {"question": "x", "max_new_tokens": 0},
                             {"question": "x", "max_new_tokens": 513},
                             {"question": "x", "max_new_tokens": 1.5},
                             {"question": "x", "max_new_tokens": "10"},
                             {"question": "x", "temperature": -0.1},
                             {"question": "x", "temperature": 1.6},
                             {"question": "x", "seed": "42"}]:
                    with self.subTest(body=body):
                        self.assertEqual(client.post("/chat", json=body).status_code, 422)
                self.assertEqual(model.resets, 2)
                load.assert_called_once()
                cors = client.options("/chat", headers={"Origin": "https://example.com", "Access-Control-Request-Method": "POST"})
                self.assertEqual(cors.headers["access-control-allow-origin"], "*")
            self.assertTrue(model.closed)


if __name__ == "__main__":
    unittest.main()
