#!/bin/bash


python=../../../.venv/
if [ -d $python ]; then
  $python/bin/python src/main.py
else
  python src/main.py
fi

