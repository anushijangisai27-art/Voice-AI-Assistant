import json
import os
from unittest.mock import Mock, patch

from django.test import SimpleTestCase


class IndianVoiceTests(SimpleTestCase):
    @patch.dict(os.environ, {"ULTRAVOX_API_KEY": "test-key", "ULTRAVOX_VOICE": ""})
    @patch("demo.views.requests.get")
    def test_voice_list_contains_only_indian_english_and_hindi(self, get):
        english = Mock(ok=True)
        english.json.return_value = {
            "results": [
                {"voiceId": "english-id", "name": "English India", "primaryLanguage": "en-IN"},
                {"voiceId": "other-id", "name": "English US", "primaryLanguage": "en-US"},
            ]
        }
        hindi = Mock(ok=True)
        hindi.json.return_value = {
            "results": [
                {"voiceId": "hindi-id", "name": "Hindi India", "primaryLanguage": "hi-IN"}
            ]
        }
        get.side_effect = [english, hindi]

        response = self.client.get("/api/voices")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [voice["id"] for voice in response.json()["voices"]],
            ["english-id", "hindi-id"],
        )
        self.assertEqual(
            [call.kwargs["params"]["primaryLanguage"] for call in get.call_args_list],
            ["en-IN", "hi-IN"],
        )

    @patch.dict(os.environ, {"ULTRAVOX_API_KEY": "test-key", "ULTRAVOX_VOICE": ""})
    @patch("demo.views.requests.post")
    def test_start_call_uses_selected_voice(self, post):
        response_from_api = Mock(ok=True, status_code=201)
        response_from_api.json.return_value = {"joinUrl": "wss://example.test", "callId": "call-id"}
        post.return_value = response_from_api

        response = self.client.post(
            "/api/start-call",
            data=json.dumps({"persona": "assistant", "voice": "indian-voice-id"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(post.call_args.kwargs["json"]["voice"], "indian-voice-id")
