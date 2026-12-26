# LinkCase

Catch capitalization mistakes in Markdown links before opening a pull request.

A link to `docs/setup.md` can open on a case-insensitive computer even when Git tracks
`docs/Setup.md`. LinkCase compares the link with Git’s spelling and prints a suggested fix.

## Try it

From the LinkCase folder, run these commands with Python 3.10+ and Git.
Replace `/path/to/repo` with a local Git checkout.

```sh
python3 -m unittest -v
python3 linkcase.py /path/to/repo
```

Example output for `[Setup](docs/setup.md)` on line 1:

```text
README.md:1: docs/setup.md -> docs/Setup.md
```

LinkCase runs offline and leaves files unchanged. Exit codes are `0` for no
mismatches, `1` for mismatches, and `2` for an error.

## Scope and contributions

This new prototype checks simple inline links and images in tracked UTF-8
`.md` files. It skips external URLs, missing targets, and ambiguous matches.
Reference-style links are outside the current scope.

A good first contribution is to add a test for a `.markdown` file, then
extend the file filter in `linkcase.py` to make it pass.

[MIT license](LICENSE)

Initial prototype, tests, and documentation were generated with ChatGPT assistance.
