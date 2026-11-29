# Queen Nyx — Web Edition

A GitHub Pages-ready browser adaptation of the uploaded Queen Nyx Tkinter chess project.

## Run locally
Open `index.html` through a local web server (ES modules and the chess.js CDN are used). For example, with Python installed:

```bash
python -m http.server 8000
```

Then visit `http://localhost:8000`.

## Publish with GitHub Pages
1. Create a new GitHub repository, for example `queen-nyx`.
2. Upload **all files and folders** from this project (keep `index.html` in the repository root).
3. Open **Settings → Pages**.
4. Under **Build and deployment**, choose **Deploy from a branch**.
5. Select branch `main` and folder `/ (root)`, then Save.
6. Wait for the Pages URL to appear.

The game is responsive and designed for desktop browsers, iPhone Safari and Android Chrome. On iPhone, use Safari's Share → Add to Home Screen to make a home-screen shortcut.

## Important conversion notes
The source project is a large Python/Tkinter desktop application. Tkinter windows, Python threads, local Stockfish executable integration, desktop sound APIs, and its original online matchmaking service cannot run unchanged in a browser. This web edition ports the browser-playable chess experience and its visual direction, with local profile/achievement storage, selectable modes, a responsive board, move history, a lightweight opponent, coach lessons, and move feedback.

This is a first web port, **not a byte-for-byte or feature-for-feature replacement** of the Python desktop application. The original Python file is not included or modified. Full parity for every custom Queen Nyx animation, GPT behavior, Stockfish analysis, and online multiplayer requires separate browser implementations and (for online play) a server.
