#!/usr/bin/env python3
# Model and effort per task class, shared by waves.py and lead.py. One table, so the lead never picks by hand.
# The classes are policy [R], not measured: each row records rounds= and outcome=, and `lead.py` logs every
# start that leaves the pick (`pick-override` in events.log), so the fit can be measured per class.
# Override a model id with LEAD_MODEL_<ALIAS> (e.g. LEAD_MODEL_STRONGEST=claude-fable-5-2) or the profile's Models line.
import os

# class: (alias, effort, what it covers)
CLASSES = {
    "read":   ("haiku",     "low",    "logs, status reads, measurements, moving files, a fixed script, a visual check"),
    "docs":   ("sonnet",    "low",    "a doc section, a config change, a known one-line fix"),
    "code":   ("sonnet",    "medium", "ordinary code with a clear brief: one module, a probe script, a known fix"),
    "multi":  ("opus",      "medium", "multi-file code, a diagnosis across systems, an algorithm, numbers that need judgement"),
    "design": ("strongest", "high",   "novel or risky work where a wrong turn costs hours: a new renderer path, a trainer, an architecture, a critic round"),
}
ORDER = ["read", "docs", "code", "multi", "design"]
IDS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5", "strongest": "claude-opus-5-5"}


def model_id(alias):
    return os.environ.get(f"LEAD_MODEL_{alias.upper()}", IDS.get(alias, alias))


def pick(cls, rounds_failed=0):
    """(model id, effort) for a task class; each failed review round moves one class up."""
    cls = cls if cls in CLASSES else "code"
    i = min(ORDER.index(cls) + int(rounds_failed), len(ORDER) - 1)
    alias, effort, _ = CLASSES[ORDER[i]]
    return model_id(alias), effort


if __name__ == "__main__":
    for c in ORDER:
        m, e = pick(c)
        print(f"{c:7} {m} / {e}  ({CLASSES[c][2]})")
