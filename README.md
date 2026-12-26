# Markdown link case checker

**Status:** Early-stage scaffold. The checker and tests are not yet in this repository.

## Why?
A link to `docs/setup.md` can work on a case-insensitive filesystem even if Git tracks `docs/Setup.md`, then break on a case-sensitive system. Checking the spelling before a pull request can catch this documentation problem.

## Planned scope
Compare local inline Markdown links and images with Git-tracked filenames, report unambiguous case mismatches, and leave files unchanged. External URLs, missing files, ambiguous matches, and reference-style links need careful handling.

## Contributing
A useful first step is to add the checker with tests for correct casing, mismatches, missing targets, and paths with fragments. Issues and pull requests are welcome.

## License
MIT. See LICENSE.
