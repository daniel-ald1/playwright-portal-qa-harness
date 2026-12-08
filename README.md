# Support portal QA harness

A Playwright and pytest suite for account visibility, SLA filters, and keyboard access in a B2B support queue.

[![Browser tests](https://github.com/daniel-ald1/playwright-portal-qa-harness/actions/workflows/ci.yml/badge.svg)](https://github.com/daniel-ald1/playwright-portal-qa-harness/actions/workflows/ci.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

![Browser test report with eight passing cases](assets/test-report.png)

[View the latest passing browser test report](https://daniel-ald1.github.io/playwright-portal-qa-harness/).

## Run the suite

Use Python 3.13 and install the dependencies in a virtual environment.

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest --html=artifacts/report.html --self-contained-html
```

pytest starts the portal on a free loopback port. Each test gets a fresh Chromium context. CI uses the same test command and uploads the HTML report with any failure traces.

Open `artifacts/report.html` to inspect results. On an assertion failure, expand the row for the trace link. To inspect the timeline locally, pass the downloaded ZIP to `python -m playwright show-trace`.

`python portal.py` serves the demo queue at `http://127.0.0.1:8000`.

## Coverage

The fixtures contain six tickets across two accounts and three SLA states. The agent queue shows both accounts. The customer queue shows Northwind only, including when a filter is applied.

Eight cases cover account visibility, each SLA state, keyboard-only filtering, and accessible table and form names.

## Limitations

Demo roles are selected by URL. The fixture has no production sign-in or persistent data. Accessibility coverage is limited to the tested names, landmarks, and keyboard path. The suite runs in Chromium.
