# Customize Your TV with Claude Code

> 📚 **NextWork learning project.** This is a practice project I built while working through NextWork's [Customize Your TV with Claude Code](https://nextwork.ai/projects/d1f93300-eaec-401a-876c-d627e974a28b) guide. It is part of my **Learning** portfolio and is fully separate from my production projects.

**Category:** Learning › Creative & Real-World AI Builds  
**Status:** 🟡 Partial

## Overview

Customizing a TV over ADB is easy to get wrong and hard to undo. This project is mostly safety rails: look before touching, save a recovery record first, change only an approved list in small batches, prove the restore works, then close the debugging port.

## Summary

The supervised cleanup workflow is built and runs end to end against a simulated Android TV: a read-only probe, a dated recovery record, a reviewed approved list disabled in small batches (with a guard that refuses essential packages), a guarded launcher handover, a verified restore, reapply, and an ADB lock-down that's proven by a refused connection. No real TV was touched.

The checks behind this are in [`docs/verification.txt`](docs/verification.txt).

## Skills & tools

Python, ADB / Android, Change management, Reversible operations, Simulation

## What I built

- `tv.py`: `probe` (read-only model/SDK/firmware/HOME owner), `backup` (dated recovery record), `candidates`, `disable LIST` (batches of 3, refuses protected packages), `launcher` (install, verify, then hand over HOME), `restore RECORD` (verified against the record), `lock` (disables ADB and proves the connection is refused), and `screenshot`.
- `faketv.py`: a stateful simulated TV that answers the same `adb shell` commands. Real TVs use `--host IP:PORT` through the real `adb` binary.
- `demo.sh`: the guide's whole flow in order, from probe to before shot, backup, review, guard test, batch disable, launcher, restore, reapply, final shot, and ADB lock.

## How to run

```bash
bash demo.sh                                   # simulated TV
# real TV (after enabling network debugging and pairing with `adb pair`):
python tv.py --host 192.168.1.50:5555 probe
```

## Verification

I ran the verification command on 2026-12-02. The full output is in [`docs/verification.txt`](docs/verification.txt).

```bash
mkdir -p docs && PYTHON=/workspace/nextwork-portfolio/.venv/bin/python bash demo.sh | tee docs/demo-run.txt && grep -q 'restore verified' docs/demo-run.txt && grep -q 'refused (good)' docs/demo-run.txt
```

## Notes

The guide uses the CleanYourTV repository's own scripts (`tools/tv.py`, `disable.sh`, `restore.sh`, `theme.sh`) on a Mac. I rebuilt the same safety sequence as one small Python CLI.

## What isn't done, and why

There's no TV. Everything ran against a simulated Android TV, so there are no real screenshots, the remote-control checks (Settings, HDMI input, three favorite apps) weren't done, and the secret mission (timing three remote routes and rearranging tiles with the physical remote) needs the real TV and remote. The guide also uses Claude Code to drive the workflow, and I wrote the CLI myself. To finish, run `tv.py --host` against your own TV, following `demo.sh`'s order.

---

Original project: <https://nextwork.ai/projects/d1f93300-eaec-401a-876c-d627e974a28b> · Part of my NextWork Learning portfolio ([hub](https://github.com/SFitz911/nextwork-portfolio)).
