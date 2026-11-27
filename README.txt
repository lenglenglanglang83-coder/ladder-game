CYBER SNAKES & LADDERS - ORIGINAL GAME WITH QR SHARING

This package keeps the original questions, answers, categories, board, ladders, snakes, scoring, dice flow, animations, and music. The added feature is the Share / QR button in the header.

RUN LOCALLY
1. Extract the ZIP.
2. Open the folder in VS Code.
3. In Terminal, run: python -m pip install -r requirements.txt
4. Run: python app.py
5. Open http://127.0.0.1:5000

PUBLISH ON RENDER
1. Upload the contents of this folder to a GitHub repository.
2. In Render, create a New Web Service and connect the repository.
3. Use build command: pip install -r requirements.txt
4. Use start command: gunicorn app:app
5. Deploy and wait for Render to give you the public HTTPS URL.
6. Open that public URL, tap Share / QR, and show the generated QR code.

IMPORTANT QR NOTE
The QR code always represents the URL currently open. A QR generated on http://127.0.0.1:5000 only works on that same computer. For classmates to open it, generate/show the QR after opening the published Render URL.

The QR library is loaded from cdnjs, so the browser needs an internet connection to generate the QR. The Copy game link button is also included.

LEADERBOARD NOTE
The leaderboard is stored in leaderboard.json. Free hosting may reset local files; use a hosted database if scores must persist permanently.
