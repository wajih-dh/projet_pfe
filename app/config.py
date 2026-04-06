from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
INPUT_VIDEOS_DIR = DATA_DIR / "input_videos"
EXTRACTED_AUDIO_DIR = DATA_DIR / "extracted_audio"
PROCESSED_AUDIO_DIR = DATA_DIR / "processed_audio"
REPORTS_DIR = DATA_DIR / "reports"
PLOTS_DIR = REPORTS_DIR / "plots"
TEMP_DIR = DATA_DIR / "temp"
RESULTS_DIR = DATA_DIR / "results"

TARGET_SAMPLE_RATE = 16000
TARGET_CHANNELS = 1
DEFAULT_N_MFCC = 13


def ensure_directories():
    INPUT_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    EXTRACTED_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)