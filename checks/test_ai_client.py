"""Offline integration checks for the actual request/response path.

Replaces the external Anthropic client with a small fake so no key, network
connection or credit is needed. Run: uv run python checks/test_ai_client.py
"""
import json
import os
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import ai


class FakeAPIError(Exception):
    pass


class FakeAPIStatusError(FakeAPIError):
    def __init__(self, status_code):
        self.status_code = status_code


class FakeAPITimeoutError(FakeAPIError):
    pass


class FakeAPIConnectionError(FakeAPIError):
    pass


class FakeReply:
    def __init__(self, text, stop_reason="end_turn"):
        self.content = [types.SimpleNamespace(type="text", text=text)]
        self.usage = types.SimpleNamespace(input_tokens=50, cache_read_input_tokens=3, output_tokens=12)
        self.stop_reason = stop_reason


class FakeClient:
    def __init__(self, reply, calls, **options):
        self.reply = reply
        self.calls = calls
        self.options = options
        self.messages = types.SimpleNamespace(create=self.create)

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class OpenRouterRequestTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.clients = []

    def exercise(self, response, action):
        def factory(**options):
            client = FakeClient(response, self.calls, **options)
            self.clients.append(client)
            return client
        fake_module = types.ModuleType("anthropic")
        fake_module.Anthropic = factory
        fake_module.APIError = FakeAPIError
        fake_module.APITimeoutError = FakeAPITimeoutError
        fake_module.APIConnectionError = FakeAPIConnectionError
        fake_module.APIStatusError = FakeAPIStatusError
        with patch.dict(sys.modules, {"anthropic": fake_module}), \
             patch.dict(os.environ, {"OPENROUTER_API_KEY": "FAKE_TEST_KEY", "OPENROUTER_MODEL": ai.DEFAULT_MODEL}), \
             patch.object(ai, "ai_available", return_value=True):
            return action()

    def test_extract_preferences_sends_system_user_and_model(self):
        expected = {"venue_type": "pub", "max_distance_km": 2,
                    "unsupported_preferences": [], "needs_clarification": False}
        answer = self.exercise(FakeReply(json.dumps(expected)), lambda: ai.extract_preferences("A pub within 2 km"))
        self.assertTrue(answer["ok"])
        self.assertEqual(answer["values"], expected)
        self.assertEqual((answer["input_tokens"], answer["output_tokens"]), (53, 12))
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0]["messages"], [{"role": "user", "content": "A pub within 2 km"}])
        self.assertIn("JSON", self.calls[0]["system"])
        self.assertEqual(self.calls[0]["model"], ai.DEFAULT_MODEL)
        self.assertEqual(self.calls[0]["thinking"], {"type": "disabled"})
        self.assertEqual(self.clients[0].options["base_url"], "https://openrouter.ai/api")

    def test_recommendation_uses_shortlist_and_validates_plan(self):
        candidates = [
            {"plan_id": 3, "venue_name": "Sample Pub A", "venue_type": "pub", "host_name": "Alex",
             "host_to_venue_km": 0.3, "mean_distance_to_host_km": 1.0},
            {"plan_id": 4, "venue_name": "Sample Pub B", "venue_type": "pub", "host_name": "Alex",
             "host_to_venue_km": 1.2, "mean_distance_to_host_km": 1.0},
        ]
        answer = self.exercise(FakeReply('{"plan_id":3,"reason":"closest_to_host"}'),
                               lambda: ai.recommend_plan("The closest pub", candidates))
        self.assertTrue(answer["ok"])
        self.assertEqual(answer["values"]["plan_id"], 3)
        self.assertIn("Sample Pub A", self.calls[0]["system"])
        self.assertIn("Sample Pub B", self.calls[0]["system"])
        self.assertIn("explanation", answer["values"])

    def test_nonexistent_recommended_plan_is_rejected(self):
        candidates = [{"plan_id": 1, "venue_name": "Sample Pub A", "venue_type": "pub",
                       "host_name": "Alex", "host_to_venue_km": 0.2, "mean_distance_to_host_km": 1.0}]
        answer = self.exercise(FakeReply('{"plan_id":999,"reason":"balanced_option"}'),
                               lambda: ai.recommend_plan("Any pub", candidates))
        self.assertFalse(answer["ok"])
        self.assertIn("not in the available shortlist", answer["message"])

    def test_malformed_response_is_not_used(self):
        answer = self.exercise(FakeReply("Not JSON"), lambda: ai.extract_preferences("A pub"))
        self.assertFalse(answer["ok"])
        self.assertIsNone(answer["values"])

    def test_cut_off_reply_is_not_used(self):
        answer = self.exercise(FakeReply("{}", stop_reason="max_tokens"),
                               lambda: ai.extract_preferences("A pub"))
        self.assertFalse(answer["ok"])
        self.assertIn("cut short", answer["message"])

    def test_missing_key_avoids_network(self):
        with patch.object(ai, "ai_available", return_value=False):
            answer = ai.extract_preferences("A pub within 2 km")
        self.assertFalse(answer["ok"])
        self.assertIn("not configured", answer["message"])
        self.assertEqual(len(self.calls), 0)

    def test_unauthorized_key_fails_safely(self):
        answer = self.exercise(FakeAPIStatusError(401), lambda: ai.extract_preferences("A pub"))
        self.assertFalse(answer["ok"])
        self.assertIn("key was rejected", answer["message"])

    def test_rate_limit_fails_safely(self):
        answer = self.exercise(FakeAPIStatusError(429), lambda: ai.extract_preferences("A pub"))
        self.assertFalse(answer["ok"])
        self.assertIn("busy", answer["message"])

    def test_timeout_fails_safely(self):
        answer = self.exercise(FakeAPITimeoutError(), lambda: ai.extract_preferences("A pub"))
        self.assertFalse(answer["ok"])
        self.assertIn("timed out", answer["message"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
