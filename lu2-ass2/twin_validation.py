"""Replay a simulated conveyor cell and check its maintenance analytics."""

import argparse
import math
from dataclasses import dataclass


AMBIENT_C = 23.0
ALPHA = 0.08
VIBRATION_EXCESS_LIMIT = 1.0
TEMPERATURE_ERROR_LIMIT = 0.60
CONFIRMATION_SAMPLES = 3
MAX_SAMPLE_AGE_S = 3


def healthy_vibration(speed):
    return 0.9 + 1.6 * speed**2


def healthy_target(speed):
    return AMBIENT_C + 32 * speed**2


@dataclass(frozen=True)
class Sample:
    asset_id: str
    second: int
    speed: float
    temperature_c: float
    vibration_mm_s: float
    quality_good: bool = True


@dataclass
class DriveTwin:
    last: Sample | None = None
    high: int = 0
    clean: int = 0
    alert: bool = False

    def accept(self, sample):
        previous = self.last
        if previous is not None and sample.second <= previous.second:
            return False
        self.last = sample
        consecutive = previous is not None and sample.second == previous.second + 1
        if not (consecutive and sample.quality_good and previous.quality_good):
            self.high = self.clean = 0
            return True

        prediction = previous.temperature_c + ALPHA * (
            healthy_target(sample.speed) - previous.temperature_c
        )
        hot = sample.temperature_c - prediction >= TEMPERATURE_ERROR_LIMIT
        rough = sample.vibration_mm_s - healthy_vibration(sample.speed) >= VIBRATION_EXCESS_LIMIT
        self.high = self.high + 1 if hot and rough else 0
        self.clean = self.clean + 1 if not hot and not rough else 0
        if self.high >= CONFIRMATION_SAMPLES:
            self.alert = True
        if self.clean >= CONFIRMATION_SAMPLES:
            self.alert = False
        return True

    def status(self, now):
        if self.last is None or now - self.last.second > MAX_SAMPLE_AGE_S:
            return "STALE"
        if not self.last.quality_good:
            return "BAD DATA"
        # A previous alert remains visible while fresh samples are collected.
        if self.high == self.clean == 0:
            return "ALERT" if self.alert else "CHECKING"
        if self.alert:
            return "ALERT"
        if self.high:
            return "WATCH"
        return "NORMAL" if self.clean >= CONFIRMATION_SAMPLES else "CHECKING"


def simulated_samples(second, temperatures):
    for asset_id in temperatures:
        affected = asset_id == "CV-01"
        speed = 0.60 if affected and second >= 40 else 0.75
        friction = min(1.0, 0.12 * (second - 30)) if affected and 30 < second <= 50 else 0.0
        target = healthy_target(speed) + 21 * friction
        temperatures[asset_id] += ALPHA * (target - temperatures[asset_id])
        vibration = healthy_vibration(speed) + 3.1 * friction + 0.04 * math.sin(second / 2)
        if asset_id == "CV-02" and 43 <= second <= 49:
            continue
        yield Sample(asset_id, second, speed, temperatures[asset_id], vibration)


def replay():
    twins = {asset: DriveTwin() for asset in ("CV-01", "CV-02")}
    temperatures = dict.fromkeys(twins, AMBIENT_C)
    last_status = {}
    events = []
    for second in range(1, 61):
        for sample in simulated_samples(second, temperatures):
            twins[sample.asset_id].accept(sample)
        for asset_id, twin in twins.items():
            status = twin.status(second)
            if status != last_status.get(asset_id):
                last_status[asset_id] = status
                events.append((second, asset_id, status))
    return events


def self_test(events):
    expected = [
        (1, "CV-01", "CHECKING"), (1, "CV-02", "CHECKING"),
        (4, "CV-01", "NORMAL"), (4, "CV-02", "NORMAL"),
        (33, "CV-01", "WATCH"), (35, "CV-01", "ALERT"),
        (46, "CV-02", "STALE"), (50, "CV-02", "CHECKING"),
        (53, "CV-01", "NORMAL"), (53, "CV-02", "NORMAL"),
    ]
    assert events == expected, events
    twin = DriveTwin()
    sample = Sample("CV-01", 1, 0.75, AMBIENT_C, 2.0)
    assert twin.accept(sample)
    assert not twin.accept(sample)
    assert twin.accept(Sample("CV-01", 2, 0.75, AMBIENT_C, 2.0, quality_good=False))
    assert twin.status(2) == "BAD DATA"
    assert twin.accept(Sample("CV-01", 3, 0.75, AMBIENT_C, 2.0))
    assert twin.status(3) == "CHECKING"

    temperature = AMBIENT_C
    for second in range(4, 8):
        temperature += ALPHA * (healthy_target(0.75) + 21 - temperature)
        good = second != 6
        assert twin.accept(Sample("CV-01", second, 0.75, temperature, 5.0, good))
        assert not twin.alert
    print("PASS: fault, speed reduction, recovery, stale data and packet-quality checks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="check the expected states")
    args = parser.parse_args()
    transitions = replay()
    for time, asset, state in transitions:
        print(f"{time:>2} s  {asset}  {state}")
    if args.self_test:
        self_test(transitions)
