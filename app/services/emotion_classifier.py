from app.domain.feature_set import FeatureSet


class EmotionClassifier:
    def classify(self, features: FeatureSet) -> str:
        if features.energy_mean > 0.05 and features.pitch_std > 25:
            return "expressive"

        if features.energy_mean > 0.045 and features.energy_std > 0.03:
            return "energetic"

        if features.pitch_std < 10 and features.energy_std < 0.015:
            return "monotone"

        if features.energy_mean < 0.03 and features.pitch_std < 18:
            return "calm"

        return "neutral"