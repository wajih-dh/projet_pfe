import os
import csv
import torch
import soundfile as sf
from dotenv import load_dotenv
from pyannote.audio import Pipeline


class DiarizationService:
    def __init__(self):
        load_dotenv()
        self.hf_token = os.getenv("HUGGINGFACE_TOKEN")

        if not self.hf_token:
            raise ValueError("HUGGINGFACE_TOKEN not found in .env file")

        self.pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-community-1",
            token=self.hf_token
        )

    def diarize_audio(
        self,
        audio_path: str,
        output_dir: str = "data/results/diarization",
        min_speakers: int = 2,
        max_speakers: int = 8
    ):
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        os.makedirs(output_dir, exist_ok=True)

        base_name = os.path.splitext(os.path.basename(audio_path))[0]
        output_rttm = os.path.join(output_dir, f"{base_name}.rttm")
        output_csv = os.path.join(output_dir, f"{base_name}_segments.csv")

        data, sample_rate = sf.read(audio_path, dtype="float32", always_2d=True)
        waveform = torch.from_numpy(data.T)

        audio_input = {
            "waveform": waveform,
            "sample_rate": sample_rate
        }

        output = self.pipeline(
            audio_input,
            min_speakers=min_speakers,
            max_speakers=max_speakers
        )

        diarization = output.speaker_diarization

        rows = []
        print("\nDiarization result:")

        for turn, speaker in diarization:
            start = round(turn.start, 2)
            end = round(turn.end, 2)
            duration = round(turn.end - turn.start, 2)

            print(f"{start:.2f}s -> {end:.2f}s : {speaker}")
            rows.append([start, end, speaker, duration])

        with open(output_rttm, "w", encoding="utf-8") as f:
            diarization.write_rttm(f)

        with open(output_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["start", "end", "speaker", "duration"])
            writer.writerows(rows)

        return {
            "audio_path": audio_path,
            "output_rttm": output_rttm,
            "output_csv": output_csv,
            "segments_count": len(rows)
        }