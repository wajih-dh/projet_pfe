from dataclasses import dataclass
from app.domain.feature_set import FeatureSet


@dataclass
class AnalysisResult:
    video_path: str
    extracted_audio_path: str
    processed_audio_path: str
    sample_rate: int
    duration: float
    features: FeatureSet

    clarity_score: float
    engagement_score: float
    global_score: float

    dominant_emotion: str = "not_computed"

    def get_interpretation(self) -> str:
        if self.global_score >= 80:
            level = "très satisfaisante"
        elif self.global_score >= 60:
            level = "correcte"
        else:
            level = "insuffisante"

        return (
            f"La performance vocale globale est {level}. "
            f"Le score de clarté est de {self.clarity_score}/100, "
            f"le score d'engagement est de {self.engagement_score}/100, "
            f"et l'émotion dominante estimée est '{self.dominant_emotion}'."
        )

    def get_summary_lines(self) -> list[str]:
        return [
            f"Clarté : {self.clarity_score}/100",
            f"Engagement : {self.engagement_score}/100",
            f"Score global : {self.global_score}/100",
            f"Emotion dominante : {self.dominant_emotion}",
        ]

    def get_recommendations(self) -> list[str]:
        recommendations = []

        if self.clarity_score < 70:
            recommendations.append("Améliorer l'articulation et maintenir un niveau vocal plus constant.")
        if self.engagement_score < 70:
            recommendations.append("Varier davantage l'intonation et l'énergie pour capter l'attention.")
        if self.features.voiced_ratio < 0.5:
            recommendations.append("Réduire les pauses trop fréquentes ou les segments peu audibles.")
        if self.features.energy_mean < 0.03:
            recommendations.append("Parler avec une intensité légèrement plus soutenue.")
        if self.features.pitch_std < 10:
            recommendations.append("Introduire plus de variation prosodique pour éviter une voix monotone.")

        if not recommendations:
            recommendations.append("La prestation est globalement satisfaisante. Continuer à maintenir ce niveau de clarté et de dynamisme.")

        return recommendations

    def to_dict(self) -> dict:
        return {
            "video_path": self.video_path,
            "extracted_audio_path": self.extracted_audio_path,
            "processed_audio_path": self.processed_audio_path,
            "sample_rate": self.sample_rate,
            "duration": self.duration,
            "clarity_score": self.clarity_score,
            "engagement_score": self.engagement_score,
            "global_score": self.global_score,
            "dominant_emotion": self.dominant_emotion,
            "interpretation": self.get_interpretation(),
            "recommendations": self.get_recommendations(),
            "features": {
                "mfcc_means": self.features.mfcc_means,
                "pitch_mean": self.features.pitch_mean,
                "pitch_std": self.features.pitch_std,
                "energy_mean": self.features.energy_mean,
                "energy_std": self.features.energy_std,
                "zcr_mean": self.features.zcr_mean,
                "zcr_std": self.features.zcr_std,
                "spectral_centroid_mean": self.features.spectral_centroid_mean,
                "spectral_centroid_std": self.features.spectral_centroid_std,
                "spectral_bandwidth_mean": self.features.spectral_bandwidth_mean,
                "spectral_bandwidth_std": self.features.spectral_bandwidth_std,
                "voiced_ratio": self.features.voiced_ratio,
            }
        }