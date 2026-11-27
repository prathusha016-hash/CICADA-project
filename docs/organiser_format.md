# Organiser Telemetry Stream Specification (Placeholder)

This document specifies the format for hackathon organizer-provided telemetry streams.

Currently, the real organizer stream has not been provided or connected.
CICADA uses the built-in `SyntheticGenerator` as the primary telemetry emitter, which follows the exact `NormalisedEvent` and `EgressPayload` specifications.

When the real organizer telemetry stream is connected:
- Protocol: HTTP POST / Syslog / File tail
- Expected fields: timestamp, host, service, metric_name, value
- Implementation file: `collector/adapters.py` (`HttpPollAdapter` and `FileTailAdapter`)
