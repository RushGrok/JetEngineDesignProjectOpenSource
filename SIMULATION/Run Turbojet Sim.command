#!/bin/bash
cd "$(dirname "$0")" || exit 1
make || exit 1
exec ./turbojet_sim
