# Algorithms in Python

How much does the choice of a repeated unit matter in compression? For twelve copies of `AB`, my archive encoder writes 50 bytes with one-byte units and just six with two-byte units. Both figures include padding and exclude file headers.

This repository brings together five of my Python projects. Each has a runnable example that checks the result against a known answer.

| Project | What to look for |
| --- | --- |
| [Archive Zipper](archive-zipper/) | A binary archive format with per-file headers, parallel run-length encoding and a reader that restores the original bytes. |
| [Moogle](moogle/) | A search engine that combines link rank with the frequency of the least common query term on each page. Adding one word to the query changes which page comes first. |
| [Patch matching](patch-matching/) | A coarse-to-fine search over four rotations. A 32 x 32 crop is rotated, then located in the original image with zero mean squared error. |
| [Decision trees](decision-trees/) | A binary tree built in a supplied feature order. Records vote at each leaf and the tree can enumerate every path to the same label. |
| [Tower of Hanoi](hanoi/) | A recursive solver with an independent board that checks every move and the final stack. |

## Run the examples

Use Python 3.11 to 3.13 in a virtual environment. From the repository root, run

```sh
python -m pip install -r requirements.txt
python check.py
```

All examples run offline and create their own inputs. To try one, run its `demo.py` directly, for example `python moogle/demo.py`. Patch matching, decision trees and Hanoi use only the standard library.

## Command-line tools

[Archive Zipper](archive-zipper/main.py) writes its own `.rzip` format. Try it with small, nonempty local files and a fresh output directory.

```sh
python archive-zipper/main.py zip -f README.md requirements.txt -o example.rzip -n 2
python archive-zipper/main.py unzip -c example.rzip -o restored
```

The archive format stores basenames, so choose distinct filenames. Use trusted inputs only. The optional password mode is experimental and unsuitable for sensitive data.

[Moogle](moogle/moogle.py) separates crawling, ranking, indexing and searching. Its [example](moogle/demo.py) builds four linked HTML pages, runs nine iterations of link ranking and compares `moon` with `moon light`. The crawler reads links inside paragraphs, and the index matches whole words with their original capitalization.

## Changes for this release

I kept the implementations and added standalone examples in place of the original course tools and inputs.

- **Archive Zipper** records the byte count before padding, limits worker processes, stops on invalid headers and refuses to overwrite extracted files or directories. Use freshly created archives for round trips.
- **Moogle** uses JSON for intermediate files, supports local HTML pages and handles whitespace and missing search terms.
- **Patch matching** defines its image types locally. **Hanoi** pairs the original solver with a new board.
- **Decision trees** keeps the original feature and label names in the API. The standalone version fixes vote counting, single-feature trees, label comparison and path enumeration. Unobserved feature combinations return `None`. The example uses fruit labels.
