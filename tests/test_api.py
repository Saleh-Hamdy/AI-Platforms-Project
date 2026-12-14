"""Offline HTTP contract tests; no model download or real inference."""
from pathlib import Path
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from jinja2.sandbox import ImmutableSandboxedEnvironment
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


class SeedTests(unittest.TestCase):
    def test_seed_is_optional(self):
        model = FakeModel()
        with patch.object(main, "load_model", return_value=model):
            with TestClient(main.app) as client:
                for body in [{"question": "x"}, {"question": "x", "seed": None},
                             {"question": "x", "seed": -1}]:
                    with self.subTest(body=body):
                        self.assertEqual(client.post("/chat", json=body).status_code, 200)
        for call in model.calls:
            self.assertTrue(0 <= call["seed"] < 2**32 - 1)


class PromptTemplateTests(unittest.TestCase):
    """The served prompt must match the one used in training (notebook.ipynb)."""

    def render(self, template):
        env = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True)
        return env.from_string(template).render(
            messages=[{"role": "system", "content": "SYS"},
                      {"role": "user", "content": "Q?"}],
            bos_token="<|begin_of_text|>", add_generation_prompt=True,
            strftime_now=lambda _: "01 Jan 2099")

    def test_date_pinned_and_one_bos(self):
        original = (Path(__file__).parents[1] / "elon_lora_adapter" /
                    "chat_template.jinja").read_text(encoding="utf-8")
        # The exported GGUF may carry the template with or without its BOS line.
        for template in [original, original.replace("{{- bos_token }}", "")]:
            text = self.render(main.training_template(template))
            self.assertTrue(text.startswith("<|begin_of_text|><|start_header_id|>system"))
            self.assertEqual(text.count("<|begin_of_text|>"), 1)
            self.assertIn("Today Date: 26 Jul 2024", text)
            self.assertNotIn("2099", text)


if __name__ == "__main__":
    unittest.main()
