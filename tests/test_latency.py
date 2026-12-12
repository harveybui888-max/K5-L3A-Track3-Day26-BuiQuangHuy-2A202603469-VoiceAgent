from __future__ import annotations

import json

from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
from pipecat.observers.base_observer import FramePushed

from voice_agent.latency import TurnLatencyObserver, latency_summary, percentile
from voice_agent.transcript import TranscriptLogger


def test_percentile():
    assert percentile([1.0, 2.0, 3.0, 4.0], 0.50) == 2.0
    assert percentile([1.0, 2.0, 3.0, 4.0], 0.90) == 4.0
    assert percentile([], 0.50) == 0.0


def test_latency_summary(tmp_path):
    path = tmp_path / "latency.jsonl"
    path.write_text(
        "\n".join(
            [
                json.dumps({"event": "latency", "latency_secs": 1.2}),
                json.dumps({"event": "latency", "latency_secs": 2.4}),
                json.dumps({"role": "user", "text": "xin chao"}),
            ]
        ),
        encoding="utf-8",
    )
    summary = latency_summary([str(path)])
    assert summary == {"count": 2, "average": 1.8, "p50": 1.2, "p90": 2.4}


async def test_latency_observer_writes_one_turn(tmp_path):
    transcript = TranscriptLogger("test", tmp_path)
    observer = TurnLatencyObserver(transcript)

    await observer.on_push_frame(
        FramePushed(
            source=object(),
            destination=object(),
            frame=UserStoppedSpeakingFrame(),
            direction=object(),
            timestamp=1,
        )
    )
    await observer.on_push_frame(
        FramePushed(
            source=object(),
            destination=object(),
            frame=BotStartedSpeakingFrame(),
            direction=object(),
            timestamp=2,
        )
    )

    records = [
        json.loads(line)
        for line in transcript.path.read_text(encoding="utf-8").splitlines()
    ]
    assert records[0]["event"] == "latency"
    assert records[0]["latency_secs"] >= 0
