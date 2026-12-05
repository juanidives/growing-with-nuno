# 0005 — Cover images for the README

## Status

Accepted — 2026-12-05

## Context

The public README is the project's portfolio page and shows the front cover of each book. Principle 2 puts every image in Google Drive, and `.gitignore` ignores image files. An image in Drive cannot be shown on the GitHub page, and the series will have 12 covers.

## Decision

1. The README's images live in `docs/assets/`, as JPEG files. `.gitignore` makes an exception for `docs/assets/*.jpg` only.
2. Each image is a small web copy, made from the cover in Drive: the front cover only, about 640 px wide. The Drive file stays the original.
3. Name: `bnn-front-cover.jpg` (example: `b01-front-cover.jpg`).
4. Only covers Juani chooses to show go there. Illustrations, candidates and every other image stay in Drive.
5. Amended 2026-12-05: README diagrams also live there, as SVG files (example: `growing-with-nuno-pipeline.svg`). SVG is text, so `.gitignore` needs no exception for it.

## Consequences

- One exception to principle 2, limited to one folder: JPEG covers and SVG diagrams for the README.
- A cover that changes in Drive needs a new web copy in `docs/assets/`.
- The conventions layout lists `docs/assets/`.
