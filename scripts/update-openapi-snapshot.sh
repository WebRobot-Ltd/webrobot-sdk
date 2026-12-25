#!/usr/bin/env bash
# Refreshes the bundled API description used for code generation (needs curl, python3 and the network).
# prepare-spec.py is the same file as in https://github.com/WebRobot-Ltd/sdks
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LIVE="$(mktemp)"; trap 'rm -f "$LIVE"' EXIT
curl -fsS https://api.webrobot.eu/api/openapi.json -o "$LIVE"
python3 "$ROOT/scripts/prepare-spec.py" "$LIVE" "$ROOT/src/main/resources/openapi/openapi-sanitized.json"
