---
title: CLI
sidebar_label: CLI
---

# CLI

`visuals` is the command-line entry point for running figure scripts and
copying the bundled examples.

## Run your own script

```bash
visuals run SCRIPT.py [args...]
```

This adds `visuals_kit` to the import path and runs the script with the
remaining arguments passed through. The script can parse arguments normally
with `argparse`.

## List or copy the examples

```bash
visuals examples                # print example script paths
visuals examples ~/my-visuals   # copy them into a folder
```

## Environment variables

| Variable | Effect |
| --- | --- |
| `VISUALS_DIR` | Override the repository data root |
| `VISUALS_BROWSER` | Browser binary used by `visuals_kit.Figure.save()` |

## Help

```bash
visuals --help
visuals run --help
```
