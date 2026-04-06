import librosa
import soundfile as sf
import numpy as np
from scipy import signal

from app.domain.audio_file import AudioFile
from app.config import TARGET_SAMPLE_RATE, PROCESSED_AUDIO_DIR


class AudioPreprocessor:
    def __init__(self, target_sr: int = TARGET_SAMPLE_RATE):
        self.target_sr = target_sr

    def load(self, audio_path: str) -> tuple[np.ndarray, int]:
        y, sr = librosa.load(audio_path, sr=self.target_sr, mono=True)
        return y, sr

    def normalize(self, y: np.ndarray) -> np.ndarray:
        max_val = np.max(np.abs(y))
        if max_val == 0:
            return y
        return y / max_val

    def highpass_filter(self, y: np.ndarray, sr: int, cutoff: float = 80.0) -> np.ndarray:
        nyquist = 0.5 * sr
        normal_cutoff = cutoff / nyquist
        b, a = signal.butter(4, normal_cutoff, btype="highpass", analog=False)
        return signal.filtfilt(b, a, y)

    def reduce_noise_gate(self, y: np.ndarray, threshold: float = 0.01) -> np.ndarray:
        y_denoised = np.copy(y)
        y_denoised[np.abs(y_denoised) < threshold] = 0.0
        return y_denoised

    def trim_silence(self, y: np.ndarray, top_db: int = 20) -> np.ndarray:
        yt, _ = librosa.effects.trim(y, top_db=top_db)
        return yt

    def save(self, y: np.ndarray, sr: int, output_path: str) -> str:
        sf.write(output_path, y, sr)
        return output_path

    def process(self, audio_path: str, analysis_id: str) -> AudioFile:
        y, sr = self.load(audio_path)

        y = self.normalize(y)
        y = self.highpass_filter(y, sr)
        y = self.reduce_noise_gate(y, threshold=0.01)
        y = self.trim_silence(y, top_db=20)

        output_path = PROCESSED_AUDIO_DIR / f"{analysis_id}_processed.wav"
        self.save(y, sr, str(output_path))

        duration = len(y) / sr if sr > 0 else 0.0

        return AudioFile(
            path=str(output_path),
            sample_rate=sr,
            duration=duration,
            channels=1
        )