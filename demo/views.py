"""
Ultravox voice demo - Django views.

Why a backend? Your Ultravox API key must stay secret. The browser never sees it:
the page asks THIS server to create a call, the server talks to Ultravox with the
key from .env, and only the temporary "joinUrl" goes back to the browser.
"""
import json
import os

import requests
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

API_URL = os.getenv("ULTRAVOX_API_URL", "https://api.ultravox.ai/api/calls")
VOICES_API_URL = f"{API_URL.rsplit('/', 1)[0]}/voices"

PERSONAS = {
    "assistant": {
        "label": "General assistant",
        "prompt": "You are a friendly, helpful voice assistant. Keep every answer short "
        "(one to three sentences) and conversational. Ask a follow-up question when it helps.",
    },
    "support": {
        "label": "Customer support agent",
        "prompt": "You are a polite customer support agent for a fictional online store "
        "called ShopEasy. Help with orders, returns and delivery questions. Keep answers "
        "short and speak naturally. If you do not know something, say so and offer to "
        "connect the customer to a human.",
    },
    "hindi": {
        "label": "Hindi / Hinglish assistant",
        "prompt": "You are a friendly voice assistant. Reply in simple Hindi or Hinglish "
        "that matches how the user speaks. Keep answers short and natural.",
    },
    "interview": {
        "label": "Interview coach",
        "prompt": "You are an interview coach. Ask the user one interview question at a "
        "time, listen to the answer, then give one short piece of feedback before asking "
        "the next question.",
    },
}


def _indian_voices(api_key):
    voices = []
    seen = set()
    for language in ("en-IN", "hi-IN"):
        resp = requests.get(
            VOICES_API_URL,
            headers={"X-API-Key": api_key},
            params={"primaryLanguage": language, "pageSize": 100},
            timeout=20,
        )
        if not resp.ok:
            raise requests.HTTPError(
                f"Ultravox voice list error {resp.status_code}: {resp.text[:300]}",
                response=resp,
            )
        body = resp.json()
        if not isinstance(body, dict) or not isinstance(body.get("results"), list):
            raise ValueError("the voice list did not contain a results array")
        for voice in body["results"]:
            if not isinstance(voice, dict):
                continue
            voice_id = voice.get("voiceId")
            voice_language = voice.get("primaryLanguage")
            if (
                voice_id
                and voice_language in ("en-IN", "hi-IN")
                and voice_id not in seen
            ):
                voices.append(
                    {
                        "id": voice_id,
                        "name": voice.get("name") or voice_id,
                        "language": voice_language,
                        "languageLabel": voice.get("languageLabel") or voice_language,
                        "previewUrl": voice.get("previewUrl"),
                    }
                )
                seen.add(voice_id)
    return voices


def _setting(name, default=""):
    # read at request time so editing .env + restart always works
    return os.getenv(name, default).strip()


def index(request):
    return render(request, "index.html")


@require_GET
def config(request):
    return JsonResponse(
        {
            "keyConfigured": bool(_setting("ULTRAVOX_API_KEY")),
            "maxCallSeconds": int(_setting("MAX_CALL_SECONDS", "180")),
            "personas": [{"id": k, "label": v["label"]} for k, v in PERSONAS.items()],
        }
    )


@require_GET
def voices(request):
    api_key = _setting("ULTRAVOX_API_KEY")
    if not api_key:
        return JsonResponse({"error": "ULTRAVOX_API_KEY is missing."}, status=500)

    try:
        available_voices = _indian_voices(api_key)
    except requests.RequestException as exc:
        return JsonResponse({"error": f"Could not load Indian voices: {exc}"}, status=502)
    except ValueError as exc:
        return JsonResponse({"error": f"Invalid response from Ultravox: {exc}"}, status=502)

    if not available_voices:
        return JsonResponse(
            {"error": "No Indian English or Hindi voices are available for this Ultravox account."},
            status=404,
        )
    return JsonResponse(
        {
            "voices": available_voices,
            "configuredVoice": _setting("ULTRAVOX_VOICE"),
        }
    )


@require_POST
def start_call(request):
    api_key = _setting("ULTRAVOX_API_KEY")
    if not api_key:
        return JsonResponse({"error": "ULTRAVOX_API_KEY is missing. Put it in the .env file and restart."}, status=500)

    try:
        data = json.loads(request.body or b"{}")
    except ValueError:
        return JsonResponse({"error": "Request body must be valid JSON."}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"error": "Request body must be a JSON object."}, status=400)
    persona = PERSONAS.get(data.get("persona"), PERSONAS["assistant"])

    payload = {"systemPrompt": persona["prompt"], "temperature": 0.4}
    voice = data.get("voice")
    if voice is not None:
        if not isinstance(voice, str) or not voice.strip() or len(voice) > 200:
            return JsonResponse({"error": "Invalid voice selection."}, status=400)
        payload["voice"] = voice.strip()
    if _setting("ULTRAVOX_MODEL"):
        payload["model"] = _setting("ULTRAVOX_MODEL")
    if _setting("ULTRAVOX_VOICE") and "voice" not in payload:
        payload["voice"] = _setting("ULTRAVOX_VOICE")
    if _setting("ULTRAVOX_SERVER_MAX_DURATION"):
        payload["maxDuration"] = f"{int(_setting('ULTRAVOX_SERVER_MAX_DURATION'))}s"

    try:
        resp = requests.post(
            API_URL,
            headers={"X-API-Key": api_key, "Content-Type": "application/json"},
            json=payload,
            timeout=20,
        )
    except requests.RequestException as exc:
        return JsonResponse({"error": f"Could not reach Ultravox: {exc}"}, status=502)

    if resp.status_code in (401, 403):
        return JsonResponse({"error": "Ultravox rejected the API key. Check ULTRAVOX_API_KEY in .env."}, status=401)
    if not resp.ok:
        return JsonResponse({"error": f"Ultravox error {resp.status_code}: {resp.text[:300]}"}, status=502)

    body = resp.json()
    join_url = body.get("joinUrl")
    if not join_url:
        return JsonResponse({"error": f"Unexpected Ultravox response: {str(body)[:300]}"}, status=502)
    return JsonResponse({"joinUrl": join_url, "callId": body.get("callId")})
