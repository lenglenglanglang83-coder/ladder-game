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
