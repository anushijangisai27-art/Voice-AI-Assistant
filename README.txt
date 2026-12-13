ULTRAVOX VOICE DEMO (Django)
============================

A small web app for talking to a voice AI agent in real time, built on the
Ultravox API. Your API key stays on the server and is never sent to the browser.

REQUIREMENTS
- Python 3.10 or newer
- Google Chrome (or another browser with microphone support)
- An Ultravox API key

SETUP
1. Open a terminal in this folder (in VS Code: Terminal > New Terminal).

2. Install the packages:

     pip install -r requirements.txt

3. Create your settings file. Copy ".env.example" to ".env":

     Windows PowerShell:   copy .env.example .env
     macOS / Linux:        cp .env.example .env

   Open ".env" and paste your key after "ULTRAVOX_API_KEY=" (no quotes, no spaces).

4. Start the server:

     python manage.py runserver

5. Open this address in Chrome:

     http://127.0.0.1:8000

   Click the microphone button, allow microphone access, and start talking.

USING THE DEMO
- Choose an agent role from the dropdown before starting a call.
- Choose an Indian English or Hindi voice from the voice dropdown. Indian English is listed first
  and is selected by default unless ULTRAVOX_VOICE is set in ".env".
- Click the microphone again (or "End call") to stop. "Mute mic" pauses your microphone.
- The conversation transcript appears on the page as you talk.

NOTES
- Calls stop automatically after MAX_CALL_SECONDS (default 180 = 3 minutes) so a demo
  does not use up your free minutes. Change this value in ".env" if you need to.
- The microphone only works on http://127.0.0.1 / localhost or on https pages,
  so use the address above and not your computer's network IP.
- How it works: the model hears your audio directly (there is no separate
  speech-to-text step) and replies in text, which a separate text-to-speech voice
  speaks. It is therefore a "speech-native model + TTS" setup, not a pure
  native speech-to-speech model.
- "Last response delay" is measured in the browser, from when the agent starts
  thinking to when it starts speaking, so treat it as an approximation.
- Voice choices are loaded from your Ultravox account. If no Indian voices appear, add or enable
  an Indian English or Hindi voice in the Ultravox voice settings.

TROUBLESHOOTING
- "API key not found": the key is missing in ".env". Add it and restart the server.
- "Ultravox rejected the API key": check for typos or extra spaces in ".env".
- "Ultravox error 4xx / 5xx": the message from Ultravox is shown on the page. It often
  means free minutes or credits have run out.
- "Microphone access was blocked": click the lock icon in the address bar, allow the
  microphone, and try again.
- After editing ".env", always stop the server (Ctrl+C) and start it again.

FILES
- manage.py ................ Django start script
- config/ .................. Django settings and URLs
- demo/views.py ............ Backend: creates the Ultravox call using your key
- templates/index.html ..... The web page (interface and call logic)
- static/ultravox-client.bundle.js ... Ultravox browser library (bundled, no internet CDN needed)
- .env.example ............. Template for your settings file
