from http.server import BaseHTTPRequestHandler
import json
import base64
import io
from gtts import gTTS

VOICE_LANG_MAP = {
    "hi-female": "hi", "hi-male": "hi",
    "en-female": "en", "en-male": "en",
    "en-kid": "en", "hi-kid": "hi",
    "cartoon-chipmunk": "en", "cartoon-monster": "en",
    "mr-female": "mr", "mr-male": "mr",
    "ta-female": "ta", "te-female": "te",
    "bn-female": "bn", "ja-female": "ja",
    "ja-male": "ja", "ko-female": "ko",
    "es-female": "es", "fr-female": "fr",
    "de-female": "de", "ar-female": "ar",
    "zh-female": "zh-CN"
}

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            data = json.loads(body.decode('utf-8'))

            text = data.get("text", "").strip()
            override_lang = data.get("tts_lang_override", "none")
            voice_key = data.get("voice", "en-female")
            emotion_key = data.get("emotion", "neutral")

            if not text:
                self.send_json(400, {"error": "Please enter text or speak first."})
                return

            tts_lang = override_lang if override_lang != "none" else VOICE_LANG_MAP.get(voice_key, "en")
            is_slow = emotion_key in ["sad", "calm", "dramatic"]

            tts = gTTS(text=text, lang=tts_lang, slow=is_slow)
            audio_stream = io.BytesIO()
            tts.write_to_fp(audio_stream)
            audio_b64 = base64.b64encode(audio_stream.getvalue()).decode("utf-8")

            self.send_json(200, {
                "translated_text": text,
                "audio_url": f"data:audio/mp3;base64,{audio_b64}"
            })
        except Exception as e:
            self.send_json(500, {"error": f"Server Error: {str(e)}"})

    def send_json(self, status_code, payload):
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode('utf-8'))
