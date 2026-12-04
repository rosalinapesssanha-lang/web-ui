# Remote Browser Workspace

A self-hosted remote Chromium desktop for a GitHub Codespace, built with Playwright, Xvfb, x11vnc, noVNC, and a small authenticated control API.

## Architecture

- Chromium runs inside the container on a virtual X display (`:99`).
- Playwright controls that same visible Chromium instance.
- noVNC exposes the desktop on port `6080` (private Codespaces forward).
- The control API and dashboard run on port `7788` (private Codespaces forward).
- The raw VNC port `5901` and Chromium debugging port `9222` are not published.
- VNC and API credentials are supplied through environment variables; no credentials are committed.

## Start in Codespaces

1. Create a Codespace for this repository and wait for the container build.
2. In the Codespaces terminal, create a local `.env` file from `.env.example` and set strong, unique values for `VNC_PASSWORD` and `BROWSER_API_TOKEN`.
3. Run `docker compose up -d --build`.
4. Open forwarded port `7788` for the dashboard and `6080` for noVNC. Keep both ports private.
5. Enter the API token in the dashboard. In noVNC, enter the VNC password.

Never commit `.env`, share the forwarded URLs publicly, or expose ports `5901` and `9222`.

## API

- `GET /health` — liveness check.
- `GET /api/status` — browser status (requires `Authorization: Bearer <BROWSER_API_TOKEN>`).
- `POST /api/navigate` with `{"url":"https://example.com"}` — navigate.
- `POST /api/back`, `POST /api/reload` — browser controls.
- `GET /api/screenshot` — current browser screenshot (PNG).

The browser API is intentionally limited to a single controlled browser session. Do not use it to automate accounts, purchases, submissions, or other consequential actions without explicit review.

## Local development

The supported runtime is Docker Compose. The app is designed for a Codespaces container with Docker-in-Docker or a Docker-capable devcontainer host.
