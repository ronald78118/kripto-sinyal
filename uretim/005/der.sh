cd "$(dirname "$0")";gcc -O3 -march=native -ffast-math -shared -fPIC -o ${1:-yagmur.so} yagmur.c -lm
