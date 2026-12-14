from pathlib import Path
ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
MODEL_DIR = ROOT_DIR / "models"
REPORT_DIR = ROOT_DIR / "reports"
DATA_FILE = DATA_DIR / "SMSSpamCollection"
MODEL_FILE = MODEL_DIR / "scamlens_pipeline.joblib"
METRICS_FILE = REPORT_DIR / "model_metrics.json"
COMPARISON_FILE = REPORT_DIR / "model_comparison.csv"
RANDOM_STATE = 42
TEST_SIZE = 0.20
