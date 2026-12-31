from pathlib import Path
import wave
import numpy as np
from faster_whisper import WhisperModel
from language.lang import Lang


class AudioLoadError(Exception):
    """Errore nel caricamento o nella validazione del file WAV."""


class SpeechToText:
    TARGET_SAMPLE_RATE = 16000

    def __init__(self, model_size="small", device="cuda", compute_type="int8_float16", lang=""):
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
        lang = (lang or "").strip()
        if lang:
            self.lang = lang.split("-")[0].lower()
        else:
            self.lang = Lang.get_system_language(short=True) or "en"

    def load_wav(self, audio_path) -> np.ndarray:
        path = Path(audio_path)
        if not path.is_file():
            raise FileNotFoundError(f"File audio non trovato: {path}")

        try:
            with wave.open(str(path), "rb") as wf:
                channels = wf.getnchannels()
                sample_width = wf.getsampwidth()#è la dimensione in byte del singolo campione (per un singolo canale)
                sample_rate = wf.getframerate()
                n_frames = wf.getnframes()
                frames = wf.readframes(n_frames)
        except (wave.Error, OSError) as exc:
            raise AudioLoadError(f"Impossibile leggere il WAV '{path}': {exc}") from exc

        if n_frames == 0 or not frames:
            raise AudioLoadError(f"File WAV vuoto: '{path}'")

        dtype_map = {
            1: np.uint8,
            2: np.int16,
            4: np.int32,
        }
        #in base al sample_width (1,2,4 byte) scelgo il tipo di dato numpy corrispondente
        #1 byte -> np.uint8, 2 byte -> np.int16, 4 byte -> np.int32
        dtype = dtype_map.get(sample_width)
        if dtype is None:
            raise AudioLoadError(f"Sample width WAV non supportato ({sample_width} byte) in '{path}'")

        audio = np.frombuffer(frames, dtype=dtype)

        if channels > 1:
            audio = audio.reshape(-1, channels).mean(axis=1)

        if sample_width == 1: #se sono 8 bit, i valori vanno da 0 a 255, quindi li normalizzo in float32 tra -1 e 1
            # Sottraendo 128.0 -> l'intervallo passa da [0, 255] a [-128, +127] (silenzio = 0.0)
            audio = (audio.astype(np.float32) - 128.0) / 128.0
        else: #Per i formati con segno (16 bit int16 o 32 bit int32), vanno gia da -128 a 128 ed il silenzio è già a 0
            max_val = float(np.iinfo(dtype).max)
            audio = audio.astype(np.float32) / max_val

        audio = np.clip(audio, -1.0, 1.0).astype(np.float32)

        if sample_rate != self.TARGET_SAMPLE_RATE:
            raise AudioLoadError(
                f"Sample rate {sample_rate} Hz non supportato da load_wav (attesi {self.TARGET_SAMPLE_RATE} Hz)"
            )

        return audio

    def transcribe(self, audio_path) -> str:
        audio = self.load_wav(audio_path)
        segments, _info = self.model.transcribe(audio, language=self.lang)
        return " ".join(segment.text.strip() for segment in segments).strip()
