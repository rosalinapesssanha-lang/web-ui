# Remote Browser Workspace

A self-hosted remote Chromium desktop for a GitHub Codespace, built with Playwright, Xvfb, x11vnc, noVNC, and an authenticated control API.

## Architecture

- Chromium runs inside the container on a virtual X display (`:99`).
- Playwright controls that same visible Chromium instance.
- noVNC desktop: port `6080`; dashboard and control API: port `7788`.
- Raw VNC (`5901`) and Chromium debugging (`9222`) are not published.
- Codespaces forwards both web ports as **private**.

## Set up the Codespace

1. Open this repository and create a Codespace. The initial build can start without credentials; the VNC service will wait/retry until configured.
2. In the Codespaces terminal, run `cp .env.example .env`.
3. Edit `.env` and replace both example values with strong, unique secrets. `VNC_PASSWORD` must be at least 6 characters; use a long password. `BROWSER_API_TOKEN` should be a long random token.
4. In Codespaces, run **Codespaces: Rebuild Container** from the Command Palette so the secrets are loaded into the container.
5. Open forwarded port `7788` for the dashboard and `6080` for noVNC. Confirm both ports remain **Private**.
6. Enter `BROWSER_API_TOKEN` in the dashboard. In noVNC, enter `VNC_PASSWORD`.

Do not commit `.env`, share the forwarded URLs publicly, or expose ports `5901` and `9222`. The example values are placeholders, not valid production credentials.

## API

- `GET /health` — liveness check.
- `GET /api/status` — browser status (requires `Authorization: Bearer <BROWSER_API_TOKEN>`).
- `POST /api/navigate` with `{"url":"https://example.com"}` — navigate.
- `POST /api/back`, `POST /api/reload` — browser controls.
- `GET /api/screenshot` — current browser screenshot (PNG).

The API controls one visible browser session. Review pages and actions yourself; do not automate account changes, purchases, submissions, or other consequential actions without explicit authorization.
