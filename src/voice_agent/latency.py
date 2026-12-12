"""Ghi đo latency từ lúc người dùng dừng nói đến lúc bot bắt đầu nói."""

from __future__ import annotations

import glob
import json
import math
import time
from pathlib import Path

from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
from pipecat.observers.base_observer import BaseObserver, FramePushed

from .transcript import TranscriptLogger


class TurnLatencyObserver(BaseObserver):
    def __init__(self, transcript: TranscriptLogger):
        super().__init__(observe_every_push=False)
        self.transcript = transcript
        self._user_stopped_at: float | None = None

    async def on_push_frame(self, data: FramePushed) -> None:
        if isinstance(data.frame, UserStoppedSpeakingFrame):
            self._user_stopped_at = time.monotonic()
        elif isinstance(data.frame, BotStartedSpeakingFrame) and self._user_stopped_at is not None:
            latency = max(0.0, time.monotonic() - self._user_stopped_at)
            self.transcript.write(
                "latency",
                "user_stop_to_bot_start",
                event="latency",
                latency_secs=round(latency, 3),
            )
            self._user_stopped_at = None


def percentile(values: list[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, math.ceil(fraction * len(ordered)) - 1))
    return ordered[index]


def latency_summary(paths: list[str]) -> dict[str, float | int]:
    values: list[float] = []
    resolved = sorted({str(Path(p)) for pattern in paths for p in glob.glob(pattern)})
    for name in resolved:
        path = Path(name)
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line:
                continue
            record = json.loads(line)
            if record.get("event") == "latency":
                value = record.get("latency_secs")
                if isinstance(value, int | float):
                    values.append(float(value))
    if not values:
        return {"count": 0, "average": 0.0, "p50": 0.0, "p90": 0.0}
    return {
        "count": len(values),
        "average": round(sum(values) / len(values), 3),
        "p50": round(percentile(values, 0.50), 3),
        "p90": round(percentile(values, 0.90), 3),
    }
