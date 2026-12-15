#!/bin/bash
cd "$(dirname "$0")"
( sleep 2 && open http://127.0.0.1:5000 ) &
python3 run_web.py
