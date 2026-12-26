#!/bin/bash
cd "$(dirname "$0")";gcc -O3 -march=native -ffast-math -shared -fPIC -o halka.so halka.c -lm
