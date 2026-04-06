from app.services.diarization_service import DiarizationService

def main():
    audio_path = "data/processed_audio/testtt_20260403_170042_processed.wav"

    service = DiarizationService()
    result = service.diarize_audio(
        audio_path=audio_path,
        output_dir="data/results/diarization",
        min_speakers=2,
        max_speakers=8
    )

    print("\nDone.")
    print("RTTM file:", result["output_rttm"])
    print("CSV file :", result["output_csv"])
    print("Segments :", result["segments_count"])


if __name__ == "__main__":
    main()