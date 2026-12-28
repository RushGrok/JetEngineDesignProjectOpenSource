#!/bin/bash
cd "$(dirname "$0")" || exit 1
exec /usr/bin/python3 turbojet_sim.py
