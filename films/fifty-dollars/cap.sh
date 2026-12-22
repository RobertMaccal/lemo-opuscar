#!/bin/sh
cd "$(dirname "$0")"; seq 0 3 | xargs -P4 -I{} .venv/bin/python cap.py {} 4
