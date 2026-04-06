from app.domain.feature_set import FeatureSet


class ClarityEvaluator:
    def __init__(self):
        pass

    def _clamp(self, value: float, min_value: float = 0.0, max_value: float = 100.0) -> float:
        return max(min_value, min(value, max_value))

    def evaluate(self, features: FeatureSet) -> float:
        score = 50.0

        # Présence vocale
        score += features.voiced_ratio * 20.0

        # Énergie moyenne
        if features.energy_mean > 0.04:
            score += 10.0
        elif features.energy_mean > 0.02:
            score += 5.0
        else:
            score -= 10.0

        # Stabilité du pitch
        if features.pitch_std < 20:
            score += 10.0
        elif features.pitch_std < 35:
            score += 5.0
        else:
            score -= 6.0

        # ZCR raisonnable
        if 0.02 <= features.zcr_mean <= 0.18:
            score += 5.0
        else:
            score -= 5.0

        # Gestion des pauses
        if features.mean_pause_duration > 1.2:
            score -= 12.0
        elif features.mean_pause_duration > 0.8:
            score -= 6.0
        elif 0.2 <= features.mean_pause_duration <= 0.6:
            score += 4.0

        if features.pause_count > 12:
            score -= 8.0
        elif 4 <= features.pause_count <= 10:
            score += 3.0

        if features.silence_ratio > 0.45:
            score -= 10.0
        elif features.silence_ratio < 0.2:
            score -= 3.0
        else:
            score += 4.0

        return round(self._clamp(score), 2)