<p align="center">
  <img src="assets/logo.png" alt="Knight Rider chess logo" width="240">
</p>
<h1 align="center">Knight Rider</h1>
<p align="center">A lightweight UCI chess engine written in C++.</p>

## Quickstart

Requires CMake 3.16+ and a C++20 compiler.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build --parallel
./build/Knightrider
```

Add the executable to your favorite UCI chess GUI to play.

## License

[MIT](LICENSE) © 2026 Viliam Holly.
