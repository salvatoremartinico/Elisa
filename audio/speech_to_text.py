from faster_whisper import WhisperModel
from language.lang import Lang

class SpeechToText:
    def __init__(self, model_size="small", device="cuda", compute_type="int8_float16",lang=""):
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
        lang = (lang or "").strip()
        if lang:
            self.lang = lang.split("-")[0].lower()
        else:
            self.lang = Lang.get_system_language(short=True) or "en"

    def transcribe(self, audio_path):
        segments, info = self.model.transcribe(audio_path, language=self.lang)
        text = " ".join(segment.text.strip() for segment in segments)
        return text.strip()
