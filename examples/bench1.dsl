# Benchmark 1: grid of squares (nested loops)
function make_grid() {
  for (i = 0; i < 5; i = i + 1) {
    for (j = 0; j < 5; j = j + 1) {
      s = square(10)
      move(s, i * 15, j * 15)
    }
  }
}

make_grid()
