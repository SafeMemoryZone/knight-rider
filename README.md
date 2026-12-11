# knight-rider

A lightweight chess engine written in C++ with a focus on clean code and solid tactical play.

## Quick Start

- Build with CMake  
- [Connect to Lichess](https://github.com/lichess-bot-devs/lichess-bot)

## Performance test

Tested on a MacBook Air (Apple M2, 8 cores: 4 performance + 4 efficiency, 16 GB RAM).  
Compiled with: `-O3 -DNDEBUG -flto -march=native`.
On this setup, knight-rider achieves about *340M leaf nodes/s* from the start position to depth 8 in perft

## Instructions

- Compile the project using cmake
- Follow the instructions https://github.com/lichess-bot-devs/lichess-bot to connect lichess to this engine

## License

This project is licensed under the MIT License.


## Regression checks

```sh
cmake -S . -B build
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
```

Tests require Python 3 and fetch doctest during configuration. Use
`-DBUILD_TESTING=OFF` for an engine-only build. The default suite runs quick perft,
UCI lifecycle, and search checks; CI runs it in Release and Debug with UBSan.

The existing deep perft cases remain opt-in:

```sh
./build/tests/correctness/perft --no-skip
```
