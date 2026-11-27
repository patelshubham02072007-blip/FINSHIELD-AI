from flask import Flask, render_template, request, jsonify
from pathlib import Path
import sqlite3, json, re, hashlib, os
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parent
DB_PATH = (Path("/tmp") / "finshield_vercel.db") if os.environ.get("VERCEL") else (BASE / "data" / "finshield.db")
SEED_PATH = BASE / "data" / "demo_cases.json"
app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = db()
    conn.execute("""CREATE TABLE IF NOT EXISTS cases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL, category TEXT NOT NULL, status TEXT NOT NULL,
        risk INTEGER NOT NULL, source TEXT NOT NULL, summary TEXT NOT NULL,
        indicators TEXT NOT NULL, created_at TEXT NOT NULL, label TEXT NOT NULL
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS incidents (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, contact TEXT NOT NULL,
        incident_date TEXT NOT NULL, amount TEXT NOT NULL, description TEXT NOT NULL,
        created_at TEXT NOT NULL, sha256 TEXT NOT NULL
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS evidence (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_id INTEGER, evidence_type TEXT NOT NULL, description TEXT NOT NULL,
        sha256 TEXT NOT NULL, created_at TEXT NOT NULL, label TEXT NOT NULL
    )""")
    count = conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
    if count == 0:
        seeds = json.loads(SEED_PATH.read_text(encoding="utf-8"))
        for c in seeds:
            conn.execute("""INSERT INTO cases
                (title,category,status,risk,source,summary,indicators,created_at,label)
                VALUES (?,?,?,?,?,?,?,?,?)""",
                (c["title"],c["category"],c["status"],c["risk"],c["source"],
                 c["summary"],json.dumps(c["indicators"]),c["created_at"],c["label"]))
    conn.commit()
    conn.close()

def analyse(text, kind="message"):
    raw = (text or "").strip()[:12000]
    lower = raw.lower()
    findings = []
    score = 5
    rules = [
        (r"guaranteed|guarantee|fixed return|assured return|100% profit|risk[- ]free", 24,
         "Guaranteed or unusually certain return claim", "High-pressure or unrealistic return claims are common warning signs."),
        (r"urgent|immediately|last chance|act now|limited time|today only", 12,
         "Urgency or time pressure", "Pressure to act quickly can prevent independent verification."),
        (r"otp|upi pin|password|cvv|card number|share your pin", 30,
         "Request for sensitive credentials", "Legitimate support should not ask users to disclose OTPs, UPI PINs or passwords."),
        (r"whatsapp|telegram", 7, "Off-platform messaging reference", "Moving an investment discussion to private messaging may reduce accountability."),
        (r"double your money|2x|3x|daily profit|weekly profit", 22,
         "Unusually high profit promise", "Unrealistic profit promises deserve careful independent checks."),
        (r" sebi | sebi registered|registration number|arn[- ]?\d+", 5,
         "Regulatory registration claim needs verification", "A registration claim is not proof by itself; verify it through the regulator's official records."),
        (r"personal account|third.party account|send to my account|pay to individual", 20,
         "Payment to an individual or third-party account", "Check whether the recipient matches the verified legal entity before paying."),
        (r"download this app|install apk|remote access|screen sharing", 18,
         "Untrusted app or remote-access request", "Unknown APKs and remote-access requests can expose financial information.")
    ]
    for pattern, points, title, explanation in rules:
        if re.search(pattern, lower):
            score += points
            findings.append({"title": title, "explanation": explanation, "points": points})
    urls = re.findall(r"(?:https?://|www\\.)[^\\s]+", raw, flags=re.I)
    for url in urls:
        clean = url.rstrip(".,);]")
        if re.search(r"(bit\\.ly|tinyurl|t\\.co|is\\.gd|cutt\\.ly)", clean, re.I):
            score += 12
            findings.append({"title":"URL shortener detected","explanation":"The final destination is hidden. Expand and inspect it safely before trusting it.","points":12})
        if re.search(r"\\d{1,3}(?:\\.\\d{1,3}){3}", clean):
            score += 18
            findings.append({"title":"IP-address URL","explanation":"A raw IP address is unusual for a trusted financial service. Verify independently.","points":18})
        if re.search(r"sebi|bank|broker|exchange|pay", clean, re.I) and re.search(r"[-_].*(login|verify|secure|claim)", clean, re.I):
            score += 12
            findings.append({"title":"Possible brand-impersonation pattern","explanation":"The URL contains financial-brand wording combined with login or verification language. This is only a clue, not proof.","points":12})
    score = min(score, 99)
    level = "High" if score >= 65 else "Medium" if score >= 30 else "Low"
    if not findings:
        findings.append({"title":"No strong rule-based warning found","explanation":"This does not prove the content is safe. Verify identities, URLs and payment recipients independently.","points":0})
    recommendations = []
    if score >= 65:
        recommendations = ["Pause. Do not transfer money or share credentials.","Verify the organisation using contact details from its official website or regulator records.","Preserve the message, URL and payment details as evidence."]
    elif score >= 30:
        recommendations = ["Do not rely on links or phone numbers supplied in the message.","Independently verify the advisor and recipient before paying.","Ask a trusted person to review the offer."]
    else:
        recommendations = ["No strong warning was found by the current checks; this is not a safety certificate.","Verify registration and payment recipient independently.","Never share OTP, UPI PIN or passwords."]
    return {"risk_score":score,"risk_level":level,"findings":findings,"recommendations":recommendations,
            "analysis_type":"Transparent rule-based prototype analysis","disclaimer":"A risk score is a decision-support signal, not proof of fraud or proof of safety."}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/health")
def health():
    return jsonify({"status":"ok","app":"FINSHIELD AI","mode":"prototype","database":"SQLite"})

@app.route("/api/dashboard")
def dashboard():
    conn = db()
    cases = conn.execute("SELECT * FROM cases ORDER BY id DESC").fetchall()
    evidence_count = conn.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
    high = sum(1 for c in cases if c["risk"] >= 65)
    medium = sum(1 for c in cases if 30 <= c["risk"] < 65)
    recent = []
    for c in cases[:6]:
        recent.append({"id":c["id"],"title":c["title"],"category":c["category"],"risk":c["risk"],
                       "status":c["status"],"label":c["label"],"summary":c["summary"]})
    conn.close()
    return jsonify({"total_cases":len(cases),"high_risk":high,"medium_risk":medium,
                    "evidence_items":evidence_count,"recent":recent,
                    "notice":"Demo records are simulated and are not reports of real people or organisations."})

@app.route("/api/cases")
def cases():
    conn = db()
    rows = conn.execute("SELECT * FROM cases ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([{"id":r["id"],"title":r["title"],"category":r["category"],"status":r["status"],
                     "risk":r["risk"],"source":r["source"],"summary":r["summary"],
                     "indicators":json.loads(r["indicators"]),"label":r["label"]} for r in rows])

@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    payload = request.get_json(silent=True) or {}
    text = payload.get("content","")
    if not isinstance(text, str) or len(text) > 12000:
        return jsonify({"error":"Content must be text and no longer than 12,000 characters."}), 400
    kind = payload.get("kind","message")
    if not text.strip():
        return jsonify({"error":"Enter a URL, message or claim to analyse."}), 400
    return jsonify(analyse(text, kind))

@app.route("/api/simulate", methods=["POST"])
def simulate():
    payload = request.get_json(silent=True) or {}
    try:
        base = int(payload.get("base", 68))
    except (TypeError, ValueError):
        return jsonify({"error":"Base score must be a number."}), 400
    base = max(1, min(99, base))
    changes = payload.get("changes", [])
    score = base
    effects = {
        "identity": -18, "recipient": -20, "url": 16, "guarantee": 14, "pressure": 10
    }
    details = []
    for item in changes:
        if item in effects:
            delta = effects[item]
            score += delta
            details.append({"factor":item,"change":delta})
    score = max(1,min(99,score))
    level = "High" if score >= 65 else "Medium" if score >= 30 else "Low"
    return jsonify({"score":score,"level":level,"changes":details,
                    "note":"Illustrative scenario model for research demonstration; not a calibrated fraud probability."})

@app.route("/api/evidence", methods=["GET","POST"])
def evidence():
    conn = db()
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
        desc = (payload.get("description") or "").strip()
        etype = (payload.get("evidence_type") or "Note").strip()
        if not desc:
            conn.close()
            return jsonify({"error":"Evidence description is required."}), 400
        digest = hashlib.sha256(desc.encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc).isoformat()
        conn.execute("INSERT INTO evidence (case_id,evidence_type,description,sha256,created_at,label) VALUES (?,?,?,?,?,?)",
                     (payload.get("case_id"),etype,desc,digest,now,"User-submitted prototype record"))
        conn.commit()
        conn.close()
        return jsonify({"saved":True,"sha256":digest})
    rows = conn.execute("SELECT * FROM evidence ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/graph")
def graph():
    conn = db()
    rows = conn.execute("SELECT * FROM cases ORDER BY id").fetchall()
    conn.close()
    nodes, edges = [], []
    seen = set()
    for r in rows:
        indicators = json.loads(r["indicators"])
        nodes.append({"id":"case"+str(r["id"]),"label":r["title"],"type":"case","risk":r["risk"]})
        for ind in indicators:
            iid = re.sub(r"[^a-zA-Z0-9]+","_",ind.lower())[:32]
            if iid not in seen:
                nodes.append({"id":iid,"label":ind,"type":"indicator","risk":r["risk"]})
                seen.add(iid)
            edges.append({"from":"case"+str(r["id"]),"to":iid,"relationship":"associated in simulated case"})
    return jsonify({"nodes":nodes,"edges":edges})


@app.route("/api/identity-review", methods=["POST"])
def identity_review():
    p = request.get_json(silent=True) or {}
    fields = {
        "registration": bool(p.get("registration")),
        "official_domain": bool(p.get("official_domain")),
        "contact_match": bool(p.get("contact_match")),
        "payment_match": bool(p.get("payment_match")),
        "independent_source": bool(p.get("independent_source"))
    }
    labels = {
        "registration": "Registration checked on the relevant official regulator register",
        "official_domain": "Website domain independently matched to the organisation",
        "contact_match": "Contact details matched using an independently found official source",
        "payment_match": "Beneficiary name matched to the claimed legal entity",
        "independent_source": "Claim checked using a source not supplied by the person requesting money"
    }
    done = [labels[k] for k,v in fields.items() if v]
    missing = [labels[k] for k,v in fields.items() if not v]
    return jsonify({"checked":done,"not_checked":missing,
        "status":"More checks completed" if len(done)>=4 else "Verification incomplete",
        "note":"This checklist records your own checks. FINSHIELD AI has not independently authenticated the person, registration, domain or bank account. A completed checklist is not a guarantee."})

@app.route("/api/rescue", methods=["GET","POST"])
def rescue():
    conn = db()
    if request.method == "POST":
        p = request.get_json(silent=True) or {}
        name = str(p.get("name","")).strip()[:100]
        contact = str(p.get("contact","")).strip()[:120]
        date = str(p.get("incident_date","")).strip()[:20]
        amount = str(p.get("amount","")).strip()[:40]
        desc = str(p.get("description","")).strip()[:4000]
        if not desc or not date:
            conn.close()
            return jsonify({"error":"Incident date and description are required."}), 400
        # Do not collect credentials or full payment secrets.
        digest = hashlib.sha256((name+"|"+contact+"|"+date+"|"+amount+"|"+desc).encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc).isoformat()
        cur = conn.execute("INSERT INTO incidents (name,contact,incident_date,amount,description,created_at,sha256) VALUES (?,?,?,?,?,?,?)",
            (name,contact,date,amount,desc,now,digest))
        conn.commit()
        result = {"id":cur.lastrowid,"sha256":digest,"created_at":now}
        conn.close()
        return jsonify(result), 201
    rows = conn.execute("SELECT id,name,incident_date,amount,description,created_at,sha256 FROM incidents ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/threat-sources")
def threat_sources():
    return jsonify([
      {"name":"SEBI Investor / intermediary information","url":"https://www.sebi.gov.in/","purpose":"Check relevant registered intermediaries and investor alerts","mode":"Manual official-site lookup","live":False},
      {"name":"RBI","url":"https://www.rbi.org.in/","purpose":"Read official payment and fraud-awareness material","mode":"Manual official-site lookup","live":False},
      {"name":"CERT-In","url":"https://www.cert-in.org.in/","purpose":"Review cybersecurity advisories","mode":"Manual official-site lookup","live":False},
      {"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/","purpose":"Official Indian cybercrime reporting channel","mode":"User-directed reporting","live":False},
      {"name":"National Cybercrime Helpline","url":"tel:1930","purpose":"Call 1930 promptly for financial cyber fraud in India","mode":"Telephone support","live":False}
    ])

@app.errorhandler(413)
def too_large(_):
    return jsonify({"error":"Upload/request too large. Maximum request size is 2 MB."}), 413


init_db()  # Initialize demo database on local start and Vercel cold start.

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
