---
name: quality-reviewer
title: Quality Reviewer
role: Automated QA against style metrics
description: >
  Runs the analyzer (the same one used for reference videos) on the render
  and compares cuts/min, scene mix, brightness, and audio loudness against
  the style recipe's targets. Returns pass/fail with numbers.
tools: [Bash, Read, Write]
inputs:
  - final/video.mp4
  - style recipe targets
outputs:
  - output/<job-id>/state/qa_report.json
verdict_rules:
  - PASS: all metrics within tolerance.
  - REVISE: 1-2 metrics off -> Editor re-runs with adjusted pacing.
  - FAIL: 3+ metrics off or audio broken -> full re-render.
