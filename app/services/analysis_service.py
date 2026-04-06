from app.domain.analysis_result import AnalysisResult
from app.services.audio_extractor import AudioExtractor
from app.services.audio_preprocessor import AudioPreprocessor
from app.services.feature_extractor import FeatureExtractor
from app.services.clarity_evaluator import ClarityEvaluator
from app.services.engagement_estimator import EngagementEstimator
from app.services.score_aggregator import ScoreAggregator
from app.services.report_generator import ReportGenerator
from app.services.emotion_classifier import EmotionClassifier
from app.services.result_exporter import ResultExporter
from app.utils.file_utils import build_analysis_id


class AnalysisService:
    def __init__(self):
        self.audio_extractor = AudioExtractor()
        self.audio_preprocessor = AudioPreprocessor()
        self.feature_extractor = FeatureExtractor()
        self.clarity_evaluator = ClarityEvaluator()
        self.engagement_estimator = EngagementEstimator()
        self.score_aggregator = ScoreAggregator()
        self.report_generator = ReportGenerator()
        self.emotion_classifier = EmotionClassifier()
        self.result_exporter = ResultExporter()

    def run(self, video_path: str) -> AnalysisResult:
        analysis_id = build_analysis_id(video_path)

        extracted_audio_path = self.audio_extractor.extract(video_path, analysis_id)
        processed_audio = self.audio_preprocessor.process(extracted_audio_path, analysis_id)
        features = self.feature_extractor.extract(processed_audio.path)

        clarity_score = self.clarity_evaluator.evaluate(features)
        engagement_score = self.engagement_estimator.estimate(features)
        global_score = self.score_aggregator.aggregate(clarity_score, engagement_score)
        dominant_emotion = self.emotion_classifier.classify(features)

        result = AnalysisResult(
            video_path=video_path,
            extracted_audio_path=extracted_audio_path,
            processed_audio_path=processed_audio.path,
            sample_rate=processed_audio.sample_rate,
            duration=processed_audio.duration,
            features=features,
            clarity_score=clarity_score,
            engagement_score=engagement_score,
            global_score=global_score,
            dominant_emotion=dominant_emotion
        )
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
                    "silence_ratio": self.features.silence_ratio,
                    "pause_count": self.features.pause_count,
                    "mean_pause_duration": self.features.mean_pause_duration,
                    "total_pause_duration": self.features.total_pause_duration
                }
            }

        report_path = self.report_generator.generate(result, analysis_id)
        print(f"Rapport généré : {report_path}")

        json_path = self.result_exporter.export_json(result, analysis_id)
        print(f"Résultats JSON exportés : {json_path}")

        return result