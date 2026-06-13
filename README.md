# Study Tracker

Study Tracker is a small macOS-only personal learning tool I built as a side project in my free time. It is my first Python project, and I made it to help me understand what I actually do during study/build sessions instead of relying on memory after the session is over.

The idea is simple: I start a session, the tracker quietly watches my active apps/windows, captures screenshots, extracts useful context through a macOS Shortcut, and then gives me a final session package that I can paste into an AI mentor or interviewer.

This is for personal learning use only. It is not meant to be a monitoring product, team analytics tool, or anything like that.

## What It Does

- I can start and stop focused study sessions from the terminal.
- It records active macOS app names, window titles, and browser URLs for Safari and Brave.
- It silently captures screenshots on macOS.
- Every batch of screenshots can be sent through a macOS Shortcut for OCR and compact context extraction.
- It appends those short context chunks into `data/context.md`.
- It deletes processed screenshots so the next batch stays clean.
- At the end of a session, it creates a markdown package with:
  - session report
  - activity logs
  - OCR/context chunks
  - a mentor/interviewer prompt
- It copies the final mentor prompt to the clipboard.

## Why I Built It

When I study backend engineering, networking, databases, systems, or coding projects, I often jump between docs, code, terminal output, browser tabs, and debugging. Later, I forget the exact path I took.

I wanted a lightweight system that passively captures enough context to help me review:

- what I studied
- what I built
- where I got stuck
- which concepts I touched
- what questions I should ask myself later

The long-term idea is to turn my study sessions into better recall, better interview practice, and better engineering judgment.

## How It Works

```text
start
  -> background worker
  -> capture app/window/browser activity
  -> capture silent screenshots
  -> every 10 screenshots call macOS Shortcut
  -> OCR + ChatGPT summarizes the batch
  -> append compact context to data/context.md
  -> delete processed screenshots

stop
  -> analyze leftover screenshots
  -> close session
  -> generate final markdown package
  -> copy mentor prompt to clipboard
```

## Commands

```bash
python main.py start
python main.py stop
python main.py report
```

You can also pass a session name:

```bash
python main.py start "Networking Study"
```

## macOS Shortcut

This project expects a Shortcut named:

```text
Study Screenshot Analyzer
```

The Shortcut should:

1. Receive a folder path.
2. Get the contents of that folder.
3. Extract text from the images.
4. Send the OCR text to ChatGPT.
5. Return a concise markdown context chunk.

I use Apple Vision OCR through Shortcuts because it works locally and keeps the Python project simple.

## Requirements

- macOS
- Python 3
- Shortcuts app
- Screen Recording permission for the terminal app
- Accessibility permission for reading active app/window info
- Optional: ChatGPT action inside Shortcuts

This project is macOS-specific because it uses:

- `screencapture`
- `osascript`
- macOS Shortcuts
- Apple Vision OCR
- `pbcopy`

## Project Structure

```text
main.py                 CLI entry point
tracker/activity.py     Active app and window title detection
tracker/browser.py      Safari and Brave URL detection
tracker/screenshots.py  Silent screenshot capture
tracker/session.py      Background tracking loop
tracker/analyzer.py     Shortcut integration and screenshot batching
tracker/database.py     SQLite session/event storage
tracker/report.py       Terminal and markdown reports
tracker/assessment.py   Final session package and mentor prompt
```

Runtime files are intentionally ignored by Git:

```text
data/
screenshots/
*.db
*.log
```

## Privacy Notes

This tool can capture sensitive screen content. I built it for my own machine and my own learning workflow.

Before publishing or sharing anything, I keep private runtime files out of Git:

- screenshots
- SQLite databases
- logs
- generated reports
- context files

## Possible Improvements

I kept the first version simple, but it can be extended in a few directions:

- Use an API directly instead of macOS Shortcuts.
- Add support for Chrome, Arc, Firefox, or other browsers.
- Add topic clustering across many sessions.
- Build a long-term skill graph from the context chunks.
- Generate spaced repetition questions.
- Add a local TUI dashboard.
- Make the OCR/AI step fully local.
- Add better tests around session lifecycle and report generation.

## Status

This is a personal side project and learning experiment. I built it to learn Python, macOS automation, SQLite, background workers, and how to design a useful learning workflow for myself.
