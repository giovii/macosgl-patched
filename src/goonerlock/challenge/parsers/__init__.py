"""Per-game GSI payload parsers.

Each parser exposes a module-level `parse(payload, metric) -> ChallengeEvent`
function that takes a raw GSI JSON dict and a metric name, returning a
normalised event the controller can feed to the evaluator.
"""
