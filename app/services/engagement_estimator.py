from app.domain.feature_set import FeatureSet


class EngagementEstimator:
    def __init__(self):
        pass

    def _clamp(self, value: float, min_value: float = 0.0, max_value: float = 100.0) -> float:
        return max(min_value, min(value, max_value))

    def estimate(self, features: FeatureSet) -> float:
        score = 40.0

        # Variation du pitch
        if 15 <= features.pitch_std <= 45:
            score += 20.0
        elif 8 <= features.pitch_std < 15:
            score += 10.0
        else:
            score -= 5.0

        # Variation de l’énergie
        if 0.02 <= features.energy_std <= 0.10:
            score += 20.0
        elif 0.01 <= features.energy_std < 0.02:
            score += 10.0
        else:
            score -= 5.0

        # Présence de voix
        score += features.voiced_ratio * 10.0

        # Rythme / pauses
        if 0.2 <= features.mean_pause_duration <= 0.7:
            score += 8.0
        elif features.mean_pause_duration > 1.2:
            score -= 10.0

        if 3 <= features.pause_count <= 10:
            score += 8.0
        elif features.pause_count > 14:
            score -= 8.0

        if features.silence_ratio > 0.5:
            score -= 10.0
        elif 0.2 <= features.silence_ratio <= 0.4:
            score += 5.0

        return round(self._clamp(score), 2)