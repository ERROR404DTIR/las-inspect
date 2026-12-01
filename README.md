# las-inspect

<p align="center"><img src="assets/banner.svg" alt="las-inspect animated banner" width="100%"></p>

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Dependencies](https://img.shields.io/badge/dependencies-none-success)](#)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A small read-only inspector for ASPRS LAS point-cloud headers. Use it to check format versions, point record layout and declared bounds before opening a large survey dataset.

## Features
- Reads LAS 1.0–1.4 public header fields.
- Reports point format, point count, record length and VLR count.
- Shows coordinate scale, offset and XYZ bounds.
- Checks header size, point-data offset and declared record extent.

## Run
Requires Python 3.9+. No installation required.

```bash
python3 main.py survey.las
python3 main.py survey.las --json
python3 main.py --self-test
```

## Scope
This reads .las headers only; it does not decompress LAZ, scan point classifications or validate spatial reference metadata in VLR payloads.

## Layout
```text
las-inspect/
├── main.py
├── assets/banner.svg
├── LICENSE
└── .github/workflows/test.yml
```

More tools and notes: [error404dt.ir](https://error404dt.ir).
