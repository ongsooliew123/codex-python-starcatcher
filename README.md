# Starcatcher

Starcatcher is a small falling-stars terminal game written with only the Python
standard library. Move your catcher along the bottom row, catch `*` stars for
points, and dodge `!` comets before they hit you.

## Run

```bash
python3 starcatcher.py
```

For a reproducible sky pattern:

```bash
python3 starcatcher.py --seed 7
```

## Controls

- `a` or `left`: move left
- `d` or `right`: move right
- `s` or Enter: stay put
- `q`: quit

The game uses command-per-turn input, so it does not require `curses` or raw
keyboard handling.

## Test

```bash
python3 -m unittest discover -s tests
```

Optional syntax check:

```bash
python3 -m py_compile starcatcher.py tests/test_starcatcher.py
```
