#!/usr/bin/env bash
# Thin wrapper — delegates to init-project.py for cross-platform compatibility.
# Windows users: run "python init-project.py" directly.
exec python3 "$(dirname "$0")/init-project.py" "$@"
