from flask import Flask, render_template, jsonify, request
import json, os, random
from threading import Lock

app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), "leaderboard.json")
lock = Lock()

CATEGORIES = {
    "law": {"name": "Cyber Law", "color": "#f3d8c6"},
    "ethics": {"name": "Digital Ethics", "color": "#cce8cf"},
    "attack": {"name": "Cyber Attack", "color": "#f5c5c7"},
    "defense": {"name": "Network Defense", "color": "#c9dcf5"},
    "recovery": {"name": "Recovery", "color": "#e4f1b7"},
}

CARDS = {
"law": [
("What law is the Cybercrime Prevention Act of 2012 in the Philippines?", "Republic Act 10175"),
("What law protects personal information in the Philippines?", "Data Privacy Act of 2012 (RA 10173)"),
("What government agency enforces the Data Privacy Act?", "National Privacy Commission (NPC)"),
("True or False: Hacking into someone's account without permission is illegal.", "True"),
("What is it called when someone steals another person's identity online to commit fraud?", "Identity theft"),
("True or False: Copying and selling pirated software is a cybercrime.", "True"),
("What is the term for posting a defamatory statement about someone online?", "Cyber libel"),
("What law protects consumers in online transactions and recognizes electronic documents?", "E-Commerce Act (RA 8792)"),
("True or False: You may share someone's private photos or videos without their consent.", "False"),
("What do we call a law that applies to crimes committed using computers and the internet?", "Cyber law"),
],
"ethics": [
("What is the term for respectful and polite behavior online?", "Netiquette"),
("True or False: It's ethical to share someone's password with friends.", "False"),
("What is it called when someone repeatedly harasses or threatens another person online?", "Cyberbullying"),
("Before sharing news online, what should you do first?", "Verify the source and fact-check it"),
("What is the practice of presenting someone else's work as your own called?", "Plagiarism"),
("True or False: Typing in ALL CAPS is generally considered shouting.", "True"),
("What should you do if you witness cyberbullying?", "Don't join in, support the victim, and report it"),
("What do we call false information spread deliberately to deceive?", "Disinformation"),
("True or False: You should ask permission before posting someone's photo.", "True"),
('What does "digital footprint" mean?', "The trail of data you leave behind online"),
],
"attack": [
("What is a fake email or message that tricks you into giving personal info called?", "Phishing"),
("What type of malware locks your files and demands payment?", "Ransomware"),
("What attack floods a website with traffic to make it unavailable?", "DDoS (Distributed Denial of Service)"),
("What is malicious software that spreads by attaching itself to other files?", "A virus"),
("What do you call a program that secretly records your keystrokes?", "A keylogger"),
("True or False: A Trojan horse pretends to be a legitimate program.", "True"),
("What is phishing done through SMS text messages called?", "Smishing"),
("What is manipulating people into revealing confidential info called?", "Social engineering"),
("What attack inserts malicious code into a website's database query?", "SQL injection"),
("What is it called when an attacker secretly intercepts communication between two parties?", "Man-in-the-middle attack"),
],
"defense": [
("What device or software filters incoming and outgoing network traffic?", "A firewall"),
("What does VPN stand for?", "Virtual Private Network"),
("What extra security step requires two forms of verification to log in?", "Two-factor authentication (2FA)"),
("True or False: Using the same password for all accounts is safe.", "False"),
("What does HTTPS in a web address indicate?", "The connection is encrypted"),
("What software detects and removes malware?", "Antivirus software"),
("What is the process of scrambling data so only authorized users can read it?", "Encryption"),
("Why should you keep your software and operating system updated?", "Updates patch security vulnerabilities"),
("What is a strong password made of?", "A long mix of letters, numbers, and symbols (or a passphrase)"),
("What system monitors a network for suspicious activity?", "An IDS (Intrusion Detection System)"),
],
"recovery": [
("What is making a copy of your data in case of loss called?", "Backup"),
('What is the "3-2-1" backup rule?', "3 copies, on 2 different media, with 1 stored offsite"),
("True or False: You should pay the ransom immediately if hit by ransomware.", "False"),
("What is a plan for restoring IT systems after a major disruption called?", "A disaster recovery plan"),
("What should you do first when you suspect your account was hacked?", "Change the password and enable 2FA"),
("What is a documented plan for responding to a security breach called?", "An incident response plan"),
("True or False: Cloud storage can be used as a backup location.", "True"),
("After an attack, why should you isolate affected devices from the network?", "To stop the threat from spreading"),
('What does "restore point" mean?', "A saved system state you can roll back to"),
("Why is it important to test your backups regularly?", "To make sure they actually work when needed"),
]
}

CATEGORY_ORDER = ["law", "ethics", "attack", "defense", "recovery"]
BOARD_CATEGORIES = {str(n): CATEGORY_ORDER[(n * 7 + n // 3) % 5] for n in range(1, 101)}
LADDERS = {4: 14, 23: 36, 43: 58, 52: 69, 65: 85, 76: 86, 82: 100}
SNAKES = {15: 7, 33: 19, 47: 26, 63: 42, 73: 55, 95: 75}

def load_scores():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (ValueError, OSError):
        return []

def save_score(name, moves):
    with lock:
        scores = load_scores()
        scores.append({"name": name[:24], "moves": int(moves)})
        scores.sort(key=lambda x: x["moves"])
        scores = scores[:50]
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(scores, f, indent=2)
        return scores[:10]

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/setup")
def setup():
    return jsonify({
        "categories": CATEGORIES,
        "board_categories": BOARD_CATEGORIES,
        "ladders": LADDERS,
        "snakes": SNAKES,
        "leaderboard": load_scores()[:10]
    })

@app.route("/api/card/<category>")
def card(category):
    if category not in CARDS:
        return jsonify({"error": "Unknown category"}), 404
    question, answer = random.choice(CARDS[category])
    distractors = [a for key, rows in CARDS.items() for q, a in rows if a != answer]
    choices = random.sample(distractors, 3) + [answer]
    random.shuffle(choices)
    return jsonify({
        "category": CATEGORIES[category]["name"],
        "question": question,
        "choices": choices,
        "correct": choices.index(answer)
    })

@app.route("/api/score", methods=["POST"])
def score():
    data = request.get_json(force=True)
    name = str(data.get("name", "Player")).strip() or "Player"
    moves = data.get("moves", 0)
    if not isinstance(moves, int) or moves < 1:
        return jsonify({"error": "Invalid score"}), 400
    return jsonify({"leaderboard": save_score(name, moves)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)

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

[]

services:
  - type: web
    name: cyber-snakes-ladders
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app
    plan: free

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--ink:#17233a;--muted:#718096;--navy:#172d50;--blue:#2866c5;--paper:#f4f7fb;--line:#e4eaf2}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:'DM Sans',sans-serif}
.topbar{background:#142746;color:white;padding:22px max(4vw,24px);display:flex;align-items:center;justify-content:space-between;gap:20px}
.eyebrow{font-size:10px;letter-spacing:2px;color:#9db8df;font-weight:800}.topbar h1{font:700 clamp(22px,3vw,32px) 'Space Grotesk';margin:4px 0 0}.topbar h1 span{color:#f6ca65}
button,input{font:inherit}button{cursor:pointer;border:0;border-radius:10px;padding:12px 16px;font-weight:800;transition:.15s}button:disabled{opacity:.45;cursor:not-allowed}.primary{background:#2866c5;color:white;box-shadow:0 5px 14px #2866c52a}.primary:hover{background:#1f55a7}.outline{background:transparent;color:inherit;border:1px solid currentColor}.full{width:100%;margin-top:10px}
.layout{max-width:1500px;margin:26px auto;padding:0 24px;display:grid;grid-template-columns:minmax(0,1.55fr) minmax(320px,.8fr);gap:22px}
.game-panel,.card-box{background:white;border:1px solid var(--line);border-radius:18px;box-shadow:0 8px 25px #1b34500a}.game-panel{padding:22px}.panel-heading{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:18px}.panel-heading h2,.card-box h2{font:700 19px 'Space Grotesk';margin:0}.panel-heading p{color:var(--muted);font-size:13px;margin:5px 0 0}.turn-pill{background:#eaf1fb;color:#285b9c;border-radius:30px;padding:8px 13px;font-size:12px;font-weight:800}
.board-wrap{width:100%;max-width:760px;margin:auto;position:relative}.board{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;background:#e9eef5;padding:5px;border-radius:13px;aspect-ratio:1/1}
.tile{position:relative;min-width:0;border:1px solid #ffffffb8;border-radius:5px;display:flex;flex-direction:column;justify-content:space-between;padding:5px;font-weight:800;color:#263348;font-size:clamp(9px,1.1vw,14px);overflow:hidden}
.tile .num{z-index:1}.tile .tile-icon{font-size:clamp(9px,1.2vw,15px);opacity:.55;align-self:flex-end}.tile.start{outline:3px solid #263348;outline-offset:-3px}.tile.finish{outline:3px solid #d49b26;outline-offset:-3px}
.token{position:absolute;z-index:6;left:50%;top:50%;transform:translate(-50%,-50%);width:24px;height:24px;border:2px solid white;border-radius:50%;display:grid;place-items:center;color:white;font-size:10px;box-shadow:0 2px 7px #0005;transition:transform .25s,box-shadow .25s}
.token.t0{background:#172d50}.token.t1{background:#e45a43}.token.t2{background:#8355bd}.token.t3{background:#159b91}
.legend{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 5px}.legend span{font-size:11px;font-weight:700;border-radius:20px;padding:6px 9px;border:1px solid #0000000c}.board-note{font-size:12px;color:var(--muted);margin-top:12px}
.side{display:flex;flex-direction:column;gap:14px}.card-box{padding:18px}.add-player{display:flex;gap:8px;margin-top:12px}.add-player input{min-width:0;flex:1;border:1px solid #dce4ee;border-radius:10px;padding:12px;outline:none}.add-player input:focus{border-color:#6596d8}.add-player button{background:#eaf1fb;color:#285b9c}.player-row{display:flex;align-items:center;justify-content:space-between;padding:9px 10px;border:1px solid var(--line);border-radius:10px;margin-top:8px;font-size:13px}.player-row.active{border-color:#5e91d4;background:#f2f7ff}.player-left{display:flex;align-items:center;gap:9px}.dot{width:10px;height:10px;border-radius:50%}.player-position{color:var(--muted);font-size:11px}
.dice-box{text-align:center}.dice{font-size:62px;line-height:1.2;color:#285b9c;display:inline-block}.dice-status{font-size:12px;color:var(--muted);margin:5px 0}
.question-box{border-top:4px solid #2866c5}.question-top{display:flex;justify-content:space-between;align-items:center;font-size:11px;color:var(--muted)}.tag{padding:5px 9px;border-radius:20px;background:#eaf1fb;color:#285b9c;font-weight:800}.question-box h2{margin:14px 0 7px}.question-box p{font-size:13px;line-height:1.55;color:#5f6e82}.feedback{font-size:12px;font-weight:700;margin-top:10px;min-height:17px}.feedback.good{color:#16834e}.feedback.bad{color:#c33e45}.leader-head{display:flex;align-items:center;justify-content:space-between;gap:8px}.leader-head span{font-size:10px;color:var(--muted)}.leaderboard{padding-left:24px;margin:12px 0 0}.leaderboard li{padding:7px 2px;border-bottom:1px solid #edf1f6;font-size:13px}.leaderboard li span{float:right;color:var(--muted)}
.modal{position:fixed;inset:0;background:#10213dcc;display:grid;place-items:center;padding:20px;z-index:10}.modal[hidden]{display:none}.modal-card{background:white;border-radius:20px;padding:30px;max-width:360px;width:100%;text-align:center}.trophy{font-size:48px}.modal-card h2{font:700 25px 'Space Grotesk'}.modal-card p{color:var(--muted);font-size:14px}
.board-overlay{position:absolute;inset:0;width:100%;height:100%;z-index:4;pointer-events:none;overflow:visible}
.ladder-art line{stroke:url(#ladderGradient);stroke-width:9;stroke-linecap:round;fill:none;filter:drop-shadow(0 2px 3px #70400b)}
.snake-shadow{stroke:#174b3c;stroke-width:32;fill:none;stroke-linecap:round;opacity:.9}
.snake-body{stroke:url(#snakeGradient);stroke-width:23;fill:none;stroke-linecap:round;filter:drop-shadow(0 3px 4px #174b3c)}
.snake-head{fill:#159b72;stroke:#064b38;stroke-width:5}.snake-eye{fill:white;stroke:#173d31;stroke-width:2}.snake-mouth{fill:none;stroke:#f8d66d;stroke-width:3;stroke-linecap:round}
.active-token{z-index:8!important;transform:translate(-50%,-50%) scale(1.35);animation:tokenGlow 1.2s infinite alternate}
@keyframes tokenGlow{from{box-shadow:0 0 5px white,0 0 12px #fff,0 0 18px currentColor}to{box-shadow:0 0 10px white,0 0 22px #70baff,0 0 34px #398cff}}
.player-row.active{border:2px solid #398cff;background:#eaf3ff;animation:playerGlow 1.4s infinite alternate}
@keyframes playerGlow{from{box-shadow:0 0 5px #398cff55}to{box-shadow:0 0 18px #398cffaa}}
.turn-pill{animation:playerGlow 1.4s infinite alternate}
.dice.rolling{animation:diceRoll .12s infinite}
@keyframes diceRoll{0%{transform:rotate(0) scale(1)}25%{transform:rotate(90deg) scale(1.15)}50%{transform:rotate(180deg) scale(1)}75%{transform:rotate(270deg) scale(1.15)}100%{transform:rotate(360deg) scale(1)}}
#rollBtn:not(:disabled):hover{transform:translateY(-3px);box-shadow:0 0 18px #398cff99}
.choices{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:14px}.choices[hidden]{display:none}
.choice{background:#f5f8fc;border:1px solid #d7e1ee;text-align:left;color:#25354b;padding:12px;line-height:1.35;font-size:13px;min-height:54px}.choice:hover{background:#e8f1ff;border-color:#6c9bd8}.choice b{color:#285b9c;margin-right:5px}
.feedback.bad{animation:wrongShake .35s}@keyframes wrongShake{0%,100%{transform:translateX(0)}25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}
@media(max-width:900px){.layout{grid-template-columns:1fr}.side{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.question-box,.side>.card-box:last-child{grid-column:span 2}}
@media(max-width:560px){.layout{padding:0 12px;margin:14px auto}.game-panel{padding:12px}.side{display:flex}.topbar{padding:17px}.tile{padding:2px}.token{width:18px;height:18px;font-size:8px}.panel-heading{align-items:flex-start;flex-direction:column}.choices{grid-template-columns:1fr}}


/* Illustrated snakes: smooth body, belly highlight, scale pattern and expressive head */
.snake-shadow{
  stroke:#123d32;
  stroke-width:35;
  fill:none;
  stroke-linecap:round;
  opacity:.78;
}
.snake-body{
  stroke:#0b7957;
  stroke-width:27;
  fill:none;
  stroke-linecap:round;
  filter:drop-shadow(0 4px 3px #123d3266);
}
.snake-belly{
  stroke:#b8e77b;
  stroke-width:9;
  fill:none;
  stroke-linecap:round;
  stroke-dasharray:4 8;
  opacity:.95;
}
.snake-scales{
  stroke:#07563f;
  stroke-width:2.5;
  fill:none;
  stroke-linecap:round;
  stroke-dasharray:2 10;
  opacity:.8;
}
.snake-head{fill:#16a36f;stroke:#064c39;stroke-width:4}
.snake-cheek{fill:#48c78d;opacity:.9}
.snake-eye-white{fill:#fff;stroke:#064c39;stroke-width:2}
.snake-pupil{fill:#102d25}
.snake-nostril{fill:#063d2e}
.snake-smile{fill:none;stroke:#064c39;stroke-width:2.5;stroke-linecap:round}
.snake-tongue{fill:none;stroke:#ef5d70;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
.snake-tail{fill:#0b7957;stroke:#064c39;stroke-width:2}


/* Music control and phone/tablet layout */
.header-actions{display:flex;align-items:center;gap:9px}
.music-toggle{background:#294568;color:#fff;border:1px solid #58749a;padding:10px 13px}
.music-toggle.music-on{background:#176b58;border-color:#65c9a7}
@media(max-width:700px){
  .topbar{align-items:flex-start;flex-wrap:wrap;padding:15px 14px}
  .header-actions{width:100%;justify-content:space-between}
  .header-actions button{flex:1}
  .layout{padding:0 10px;margin:10px auto;gap:12px}
  .game-panel{padding:9px;border-radius:13px}
  .panel-heading{margin:5px 3px 12px}
  .panel-heading h2{font-size:17px}
  .panel-heading p{font-size:11px}
  .turn-pill{font-size:10px;padding:7px 10px}
  .board{gap:2px;padding:3px;border-radius:8px}
  .tile{border-radius:3px;padding:2px;font-size:clamp(8px,2.2vw,11px)}
  .tile .tile-icon{font-size:clamp(7px,1.8vw,10px)}
  .token{width:clamp(15px,4vw,21px);height:clamp(15px,4vw,21px);font-size:8px;border-width:1px}
  .legend{gap:5px;margin:9px 0 3px}
  .legend span{font-size:9px;padding:5px 7px}
  .side{display:flex;gap:10px}
  .card-box{padding:13px;border-radius:13px}
  .choices{grid-template-columns:1fr;gap:7px}
  .choice{min-height:45px;padding:11px;font-size:12px}
  .primary,.add-player button{min-height:44px}
  .add-player input{font-size:16px;min-height:44px}
  .dice{font-size:52px}
}
@media(max-width:380px){
  .topbar h1{font-size:21px}
  .tile .tile-icon{display:none}
  .board-note{font-size:10px}
}


/* QR share modal */
.share-button{background:#f2c96d;color:#172d50;border:1px solid #ffe3a0;padding:10px 13px}
.share-button:hover{background:#ffda83;transform:translateY(-1px)}
.share-card{position:relative;max-width:390px;padding:28px 24px 22px}
.share-close{position:absolute;right:12px;top:10px;background:#edf2f8;color:#34445a;border-radius:50%;width:36px;height:36px;padding:0;font-size:24px;line-height:1}
.share-symbol{font-size:32px;color:#2866c5}
.share-card h2{margin:7px 0}
.share-card>p{line-height:1.5}
.qr-frame{width:244px;min-height:244px;margin:18px auto 12px;padding:12px;background:#fff;border:1px solid #e2e9f2;border-radius:16px;display:grid;place-items:center;color:#718096;font-size:12px}
.qr-frame img,.qr-frame canvas{max-width:100%;height:auto!important}
.share-url{font-size:11px;line-height:1.4;color:#52647c;background:#f3f6fa;border:1px solid #e3eaf2;border-radius:9px;padding:9px;overflow-wrap:anywhere;max-height:58px;overflow:auto;text-align:left}
.share-hint{font-size:11px!important;margin:12px 0 0;color:#718096}
@media(max-width:700px){.header-actions{flex-wrap:wrap}.header-actions button{min-width:0}.share-card{padding:26px 18px 18px}}
