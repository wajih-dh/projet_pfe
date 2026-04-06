import numpy as np
import librosa

from app.domain.feature_set import FeatureSet
from app.config import TARGET_SAMPLE_RATE, DEFAULT_N_MFCC


class FeatureExtractor:
    def __init__(self, n_mfcc: int = DEFAULT_N_MFCC):
        self.n_mfcc = n_mfcc

    def extract_mfcc(self, y: np.ndarray, sr: int) -> list[float]:
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=self.n_mfcc)
        return np.mean(mfcc, axis=1).tolist()

    def extract_pitch_data(self, y: np.ndarray, sr: int):
        f0, _, _ = librosa.pyin(
            y,
            fmin=librosa.note_to_hz("C2"),
            fmax=librosa.note_to_hz("C7")
        )

        pitch_series = np.nan_to_num(f0, nan=0.0)
        valid_f0 = f0[~np.isnan(f0)]

        if len(valid_f0) == 0:
            return 0.0, 0.0, 0.0, pitch_series.tolist()

        pitch_mean = float(np.mean(valid_f0))
        pitch_std = float(np.std(valid_f0))
        voiced_ratio = float(len(valid_f0) / len(f0)) if len(f0) > 0 else 0.0

        return pitch_mean, pitch_std, voiced_ratio, pitch_series.tolist()

    def extract_energy_data(self, y: np.ndarray):
        rms = librosa.feature.rms(y=y)[0]
        return float(np.mean(rms)), float(np.std(rms)), rms.tolist()

    def extract_zcr_stats(self, y: np.ndarray):
        zcr = librosa.feature.zero_crossing_rate(y)[0]
        return float(np.mean(zcr)), float(np.std(zcr))

    def extract_spectral_centroid_stats(self, y: np.ndarray, sr: int):
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        return float(np.mean(centroid)), float(np.std(centroid))

    def extract_spectral_bandwidth_stats(self, y: np.ndarray, sr: int):
        bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
        return float(np.mean(bandwidth)), float(np.std(bandwidth))

    def build_voice_activity_series(self, energy_series: list[float], threshold_ratio: float = 0.3) -> list[int]:
        if not energy_series:
            return []
        threshold = max(energy_series) * threshold_ratio
        return [1 if e >= threshold else 0 for e in energy_series]

    def extract(self, audio_path: str) -> FeatureSet:
        y, sr = librosa.load(audio_path, sr=TARGET_SAMPLE_RATE, mono=True)

        mfcc_means = self.extract_mfcc(y, sr)
        pitch_mean, pitch_std, voiced_ratio, pitch_series = self.extract_pitch_data(y, sr)
        energy_mean, energy_std, energy_series = self.extract_energy_data(y)
        zcr_mean, zcr_std = self.extract_zcr_stats(y)
        spectral_centroid_mean, spectral_centroid_std = self.extract_spectral_centroid_stats(y, sr)
        spectral_bandwidth_mean, spectral_bandwidth_std = self.extract_spectral_bandwidth_stats(y, sr)
        voice_activity_series = self.build_voice_activity_series(energy_series)

        import numpy as np
import librosa

from app.domain.feature_set import FeatureSet
from app.config import TARGET_SAMPLE_RATE, DEFAULT_N_MFCC


class FeatureExtractor:
    def __init__(self, n_mfcc: int = DEFAULT_N_MFCC):
        self.n_mfcc = n_mfcc

    def extract_mfcc(self, y: np.ndarray, sr: int) -> list[float]:
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=self.n_mfcc)
        return np.mean(mfcc, axis=1).tolist()

    def extract_pitch_data(self, y: np.ndarray, sr: int):
        f0, _, _ = librosa.pyin(
            y,
            fmin=librosa.note_to_hz("C2"),
            fmax=librosa.note_to_hz("C7")
        )

        pitch_series = np.nan_to_num(f0, nan=0.0)
        valid_f0 = f0[~np.isnan(f0)]

        if len(valid_f0) == 0:
            return 0.0, 0.0, 0.0, pitch_series.tolist()

        pitch_mean = float(np.mean(valid_f0))
        pitch_std = float(np.std(valid_f0))
        voiced_ratio_pitch = float(len(valid_f0) / len(f0)) if len(f0) > 0 else 0.0

        return pitch_mean, pitch_std, voiced_ratio_pitch, pitch_series.tolist()

    def extract_energy_data(self, y: np.ndarray):
        rms = librosa.feature.rms(y=y)[0]
        return float(np.mean(rms)), float(np.std(rms)), rms.tolist()

    def extract_zcr_stats(self, y: np.ndarray):
        zcr = librosa.feature.zero_crossing_rate(y)[0]
        return float(np.mean(zcr)), float(np.std(zcr))

    def extract_spectral_centroid_stats(self, y: np.ndarray, sr: int):
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        return float(np.mean(centroid)), float(np.std(centroid))

    def extract_spectral_bandwidth_stats(self, y: np.ndarray, sr: int):
        bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
        return float(np.mean(bandwidth)), float(np.std(bandwidth))

    def smooth_binary_series(self, values: list[int], min_run: int = 3) -> list[int]:
        if not values:
            return values

        smoothed = values[:]
        start = 0

        while start < len(smoothed):
            end = start
            while end < len(smoothed) and smoothed[end] == smoothed[start]:
                end += 1

            run_length = end - start
            if run_length < min_run:
                replacement = smoothed[start - 1] if start > 0 else (smoothed[end] if end < len(smoothed) else smoothed[start])
                for i in range(start, end):
                    smoothed[i] = replacement

            start = end

        return smoothed

    def build_voice_activity_series(self, energy_series: list[float]) -> list[int]:
        if not energy_series:
            return []

        arr = np.array(energy_series)
        threshold = max(np.mean(arr) * 0.8, np.max(arr) * 0.18)
        raw = [1 if e >= threshold else 0 for e in arr.tolist()]
        return self.smooth_binary_series(raw, min_run=3)

    def extract_pause_metrics(self, voice_activity_series: list[int], hop_length: int = 512, sr: int = 16000):
        if not voice_activity_series:
            return 0, 0.0, 0.0, 0.0, 0.0

        frame_duration = hop_length / sr
        silence_runs = []

        start = 0
        while start < len(voice_activity_series):
            if voice_activity_series[start] == 0:
                end = start
                while end < len(voice_activity_series) and voice_activity_series[end] == 0:
                    end += 1
                silence_runs.append(end - start)
                start = end
            else:
                start += 1

        pause_durations = [run * frame_duration for run in silence_runs if run * frame_duration >= 0.2]

        pause_count = len(pause_durations)
        total_pause_duration = float(sum(pause_durations))
        mean_pause_duration = float(np.mean(pause_durations)) if pause_durations else 0.0

        voiced_ratio = float(sum(voice_activity_series) / len(voice_activity_series))
        silence_ratio = 1.0 - voiced_ratio

        return pause_count, mean_pause_duration, total_pause_duration, voiced_ratio, silence_ratio

    def extract(self, audio_path: str) -> FeatureSet:
        y, sr = librosa.load(audio_path, sr=TARGET_SAMPLE_RATE, mono=True)

        mfcc_means = self.extract_mfcc(y, sr)
        pitch_mean, pitch_std, _, pitch_series = self.extract_pitch_data(y, sr)
        energy_mean, energy_std, energy_series = self.extract_energy_data(y)
        zcr_mean, zcr_std = self.extract_zcr_stats(y)
        spectral_centroid_mean, spectral_centroid_std = self.extract_spectral_centroid_stats(y, sr)
        spectral_bandwidth_mean, spectral_bandwidth_std = self.extract_spectral_bandwidth_stats(y, sr)

        voice_activity_series = self.build_voice_activity_series(energy_series)
        pause_count, mean_pause_duration, total_pause_duration, voiced_ratio, silence_ratio = self.extract_pause_metrics(
            voice_activity_series, sr=sr
        )

        return FeatureSet(
            mfcc_means=mfcc_means,
            pitch_mean=pitch_mean,
            pitch_std=pitch_std,
            energy_mean=energy_mean,
            energy_std=energy_std,
            zcr_mean=zcr_mean,
            zcr_std=zcr_std,
            spectral_centroid_mean=spectral_centroid_mean,
            spectral_centroid_std=spectral_centroid_std,
            spectral_bandwidth_mean=spectral_bandwidth_mean,
            spectral_bandwidth_std=spectral_bandwidth_std,
            voiced_ratio=voiced_ratio,
            silence_ratio=silence_ratio,
            pause_count=pause_count,
            mean_pause_duration=mean_pause_duration,
            total_pause_duration=total_pause_duration,
            pitch_series=pitch_series,
            energy_series=energy_series,
            voice_activity_series=voice_activity_series
        )