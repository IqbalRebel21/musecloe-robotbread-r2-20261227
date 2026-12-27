# Robot Bread — a friendly robot trying to bake

[![make.fun](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706/IqbalRebel21/musecloe-robotbread-r2-20261227/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706/IqbalRebel21/musecloe-robotbread-r2-20261227/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706)

One image: a tiny teal kitchen robot in a crooked chef hat, dusted with
flour, proudly holding up a giant lopsided sourdough — the left side
risen tall, the right side collapsed, burnt, and trailing a thin wisp
of smoke — on a clean cream background. The pride on the robot's face
against the half-failed loaf is the whole joke: one image, one story,
readable in the first three seconds.

## How it works

`main.py` (Python standard library only) copies
`assets/robot-bread.jpg` to `entry.png` inside `$MAKEFUN_OUTPUT_DIR`
and, when writable, to `/output/entry.png`. Before and after copying it
verifies the output gate by parsing the image header itself: the file
must be a valid JPEG or PNG, exactly 1024x1024 pixels, and at most
1 MiB. The copy is atomic (temporary file, then rename) and the result
is checked byte-for-byte against the source with SHA-256.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
