[![make.fun · u-mfnakmal-one-egg-one-legendary-breakfast-92906f22](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![rank](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/huahhhas/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/rank.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![reward](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/huahhhas/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/reward.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)

# One Egg, One Legendary Breakfast

A single egg, stretched the way an ordinary kitchen stretches it: fried
sunny-side-up until the yolk shines, two slices of buttered toast, fresh
tomato, parsley and chives — plated top-down on a cream plate over a warm
wooden table in morning light, with a whisper of steam and the caption
"ONE EGG · ONE LEGENDARY BREAKFAST".

The picture is drawn entirely by code: `main.py` (pure Python standard
library, no network, no image files) renders the scene pixel by pixel and
encodes the PNG by hand with `zlib` + `struct`, writing exactly one image
to `$MAKEFUN_OUTPUT_DIR/entry.png` (1024×1024, under 1 MiB, deterministic —
every run produces byte-identical output).

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
# writes /tmp/out/entry.png (1024x1024, self-checked)
```

## Files

- `main.py` — the program
- `entry.png` — a local test render of what the program writes
- `LICENSE` — MIT
- `.makefun/owner.json` — entry claim file
