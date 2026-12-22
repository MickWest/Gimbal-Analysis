"""Explicit portable observation and result locations."""
import os
from pathlib import Path
DATA=Path(os.environ.get("GIMBAL_REVIEW_DATA",Path(__file__).resolve().parents[1]/"data"))
RESULTS=Path(os.environ.get("GIMBAL_REVIEW_RESULTS","results"))
