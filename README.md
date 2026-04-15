# Custom Hdiff Builder

This repository provides a Python-based pipeline to generate update packages by comparing two game versions. It detects changed files, builds binary diff patches, and prepares clean update metadata.

The tool is designed for large game distributions and launcher-based patch systems.

---

### Requirements
- Install [python](https://www.python.org/downloads/)

---

## Overview

The workflow compares three directories:

* **OLD_VERSION** — previous game build
* **NEW_VERSION** — updated game build
* **UPDATE_DIR** — generated update output

The pipeline produces:

* Copied changed files
* Binary patch files (`.hdiff`)
* Patch list manifest
* Obsolete file delete list

All rules are deterministic and partially hardcoded to protect critical files and game package structures.

---

## Modules

### diff.py

Compares files between OLD and NEW versions.

Features:

* SHA256 hash comparison
* Size mismatch detection
* Whitelist forced updates
* Blacklist filtering
* Conditional blacklist override for config files
* Permanent rules for specific filenames
* Copies changed files into UPDATE_DIR

---

### hdiff.py

Builds binary patches using **hdiffz.exe**.

Features:

* Generates `.hdiff` patch files
* Multiple compression modes (fast / normal / maximum)
* Skips blacklisted files and extensions
* Removes original file after successful patch generation
* Produces `hdifffiles.txt` manifest

---

### delete.py

Detects files that exist in OLD_VERSION but not in NEW_VERSION.

Features:

* Generates obsolete file list
* Writes `deletefiles.txt` only if entries exist
* No empty delete list files are created
* Honors blacklist rules with conditional overrides

---

## Permanent Hardcoded Rules

These rules are enforced in code and do not require config changes.

---

## Configuration

All base paths and standard filters are defined in:

```
config.py
```

Example fields:

```
OLD_VERSION
NEW_VERSION
UPDATE_DIR

BLACKLIST_DIRS
BLACKLIST_FILES
BLACKLIST_EXTS
WHITELIST_FILES

HDIFF_MODE
```

HDIFF_MODE options:

```
fast
normal
maximum
```

---

## Typical Workflow

Run in this order:

```
python diff.py
python hdiff.py
python delete.py
```

Result:

* UPDATE_DIR contains update payload
* `.hdiff` patch files created
* manifest lists generated
* obsolete file list generated only when needed

---

## Safety Notes

* All hashing uses SHA256
* Patch files are validated before keeping
* Empty or failed patch outputs are automatically removed
* Read-only flags are cleared before file operations
* Critical config files are protected via conditional rules

---

## Intended Use

This toolkit is suitable for:

* Game launcher patch systems
* Game distributions
* Versioned binary content delivery
* Large asset bundle updates
