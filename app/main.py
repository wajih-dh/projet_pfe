import argparse
from pathlib import Path

from app.config import ensure_directories
from app.services.analysis_service import AnalysisService


def parse_args():
    parser = argparse.ArgumentParser(
        description="Analyse vocale automatique d'une vidéo de cours"
    )
    parser.add_argument(
        "video",
        nargs="?",
        default="data/input_videos/testtt.mp4",
        help="Chemin vers la vidéo à analyser"
    )
    return parser.parse_args()


def main():
    ensure_directories()
    args = parse_args()

    video_path = Path(args.video)

    if not video_path.exists():
        print(f"Erreur : fichier introuvable -> {video_path}")
        return

    if not video_path.is_file():
        print(f"Erreur : le chemin fourni n'est pas un fichier -> {video_path}")
        return

    try:
        service = AnalysisService()
        result = service.run(str(video_path))

        print("\n=== ANALYSIS RESULT ===")
        print(f"Video: {result.video_path}")
        print(f"Extracted audio: {result.extracted_audio_path}")
        print(f"Processed audio: {result.processed_audio_path}")
        print(f"Sample rate: {result.sample_rate}")
        print(f"Duration: {result.duration:.2f} sec")
        print(f"Pause count: {result.features.pause_count}")
        print(f"Mean pause duration: {result.features.mean_pause_duration:.2f} sec")
        print(f"Total pause duration: {result.features.total_pause_duration:.2f} sec")
        print(f"Voiced ratio: {result.features.voiced_ratio:.2f}")
        print(f"Silence ratio: {result.features.silence_ratio:.2f}")
        print(f"Clarity score: {result.clarity_score}/100")
        print(f"Engagement score: {result.engagement_score}/100")
        print(f"Global score: {result.global_score}/100")
        print(f"Dominant emotion: {result.dominant_emotion}")
        print(f"Interpretation: {result.get_interpretation()}")

    except Exception as e:
        print(f"Erreur pendant l'analyse : {e}")


if __name__ == "__main__":
    main()  