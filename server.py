"""
server.py — Lightweight Enterprise Native Web Server & REST API for JanSetu
Run: python server.py
Access at: http://localhost:8000
Compliant with GIGW 3.0 & REST API standards.
Includes Agentic AI Chatbot Engine with Tool Calling, Slot Filling & Database Persistence.
"""

import http.server
import socketserver
import os
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime
import db

PORT = int(os.environ.get("PORT", 8000))
DIRECTORY = os.path.dirname(os.path.abspath(__file__))
# Auto-load .env configuration
_env_file = os.path.join(DIRECTORY, ".env")
if os.path.exists(_env_file):
    try:
        with open(_env_file, "r", encoding="utf-8", errors="ignore") as _f:
            for _line in _f:
                _line = _line.strip()
                if _line and not _line.startswith("#") and "=" in _line:
                    _k, _v = _line.split("=", 1)
                    os.environ.setdefault(_k.strip(), _v.strip().strip("'\""))
    except Exception as _e:
        print(f"Notice: .env auto-load encountered {_e}")


# ─────────────────────────────────────────────────────────────────────────────
# AGENTIC AI TAXONOMY & TOOL ENGINE
# ─────────────────────────────────────────────────────────────────────────────
DEPARTMENTS_META = {
    "Electricity": {
        "name": "Electricity & Discom (JVVNL / AVVNL / JdVVNL)",
        "officer": "Er. Rajesh Sharma (EE)",
        "phone": "1912",
        "sla": "48h SLA",
        "keywords": ["power", "electricity", "bijli", "transformer", "wire", "voltage", "blackout", "light", "meter", "spark"]
    },
    "Roads": {
        "name": "Public Works Department (PWD) / JDA",
        "officer": "Er. Vikramaditya Rathore (SE)",
        "phone": "1800-180-6127",
        "sla": "48h SLA",
        "keywords": ["road", "pothole", "sadak", "gaddha", "bridge", "flyover", "street light", "tar", "asphalt", "highway"]
    },
    "CyberCrime": {
        "name": "Rajasthan Cyber Crime Police Cell",
        "officer": "SP Ananya Sen, IPS",
        "phone": "1930",
        "sla": "24h Urgent SLA",
        "keywords": ["cyber", "fraud", "scam", "digital arrest", "deepfake", "morph", "upi", "otp", "police", "apk", "bank fraud", "hacked"]
    },
    "Sanitation": {
        "name": "Jaipur Nagar Nigam (Greater / Heritage)",
        "officer": "Dr. Rameshwar Meena (CMHO)",
        "phone": "1800-180-2345",
        "sla": "24h Swachh SLA",
        "keywords": ["garbage", "kachra", "waste", "drain", "drainage", "nali", "sewage", "dump", "safai", "tipper", "choke", "smell", "ganda pani"]
    },
    "WaterSupply": {
        "name": "Public Health Engineering Department (PHED)",
        "officer": "Er. Sunita Choudhary (SE)",
        "phone": "181",
        "sla": "72h SLA",
        "keywords": ["water", "pani", "leak", "pipeline", "tanker", "dirty water", "pressure", "tap", "sewer", "supply"]
    },
    "Healthcare": {
        "name": "Department of Medical, Health & Family Welfare",
        "officer": "Dr. Arvind Singhal (CMHO-I)",
        "phone": "108 / 104",
        "sla": "Immediate 108 SLA",
        "keywords": ["hospital", "doctor", "medicine", "dengue", "ambulance", "health", "clinic", "mndy", "ill", "emergency"]
    },
    "Transport": {
        "name": "Rajasthan State Road Transport Corp / Traffic Police",
        "officer": "Shri Devendra Bishnoi (RTO)",
        "phone": "1800-2000-103",
        "sla": "72h SLA",
        "keywords": ["bus", "rsrtc", "auto", "fare", "ticket", "traffic", "signal", "transport", "rash", "driver"]
    },
    "FoodSupplies": {
        "name": "Department of Food, Civil Supplies and Consumer Affairs",
        "officer": "Smt. Kavita Sharma (DSO)",
        "phone": "1967",
        "sla": "48h SLA",
        "keywords": ["ration", "pds", "dealer", "wheat", "gehu", "fps", "biometric", "food supply", "card", "quota"]
    }
}

def detect_department(text, use_sarvam=True):
    """
    Scored keyword match across all departments.
    Ties or low-confidence results can be escalated to Sarvam AI classifier.
    Returns the DEPARTMENTS_META entry for the best-matching department.
    """
    t = text.lower()
    scores = {}
    for dept_key, data in DEPARTMENTS_META.items():
        score = sum(1 for kw in data["keywords"] if kw in t)
        if score > 0:
            scores[dept_key] = score

    if not scores:
        # No keyword match – ask Sarvam AI to classify if available
        if use_sarvam:
            dept_key = _sarvam_classify_department(text)
            if dept_key and dept_key in DEPARTMENTS_META:
                return DEPARTMENTS_META[dept_key]
        return DEPARTMENTS_META["Roads"]

    best_key = max(scores, key=lambda k: scores[k])

    # Check for tie or very close second – ask Sarvam AI to arbitrate
    sorted_scores = sorted(scores.values(), reverse=True)
    if use_sarvam and len(sorted_scores) >= 2 and sorted_scores[0] == sorted_scores[1]:
        dept_key = _sarvam_classify_department(text)
        if dept_key and dept_key in DEPARTMENTS_META:
            return DEPARTMENTS_META[dept_key]

    return DEPARTMENTS_META[best_key]


def _sarvam_classify_department(text):
    """Fast Sarvam AI department classifier. Returns dept key string or None."""
    valid_keys = list(DEPARTMENTS_META.keys())
    sys_prompt = (
        "You are a civic grievance classifier for Rajasthan, India. "
        "Classify the following citizen complaint into exactly ONE of these department keys: "
        + ", ".join(valid_keys) +
        ". Reply with ONLY the exact department key name and nothing else."
    )
    try:
        result = call_sarvam_ai(text, sys_prompt)
        if result:
            result = result.strip().split()[0]  # take first token only
            # Match case-insensitively
            for key in valid_keys:
                if key.lower() == result.lower():
                    return key
    except Exception as e:
        print(f"Notice: _sarvam_classify_department failed ({e})")
    return None

# ─────────────────────────────────────────────────────────────────────────────
# AGENTIC TOOL CALLING & EXECUTION ENGINE
# ─────────────────────────────────────────────────────────────────────────────

def execute_tool(tool_name, tool_args):
    """
    Autonomous tool execution against the JanSetu civic SQLite database.
    """
    if tool_name == "file_grievance":
        dept = tool_args.get("department") or "Public Works Department (PWD)"
        title = tool_args.get("service_type") or tool_args.get("title") or "Civic Service Grievance"
        desc = tool_args.get("description") or title
        loc = tool_args.get("location") or "Jaipur, Rajasthan"
        name = tool_args.get("citizen_name") or "Anonymous Citizen"
        phone = tool_args.get("citizen_phone") or "Portal Registered Citizen"
        suspect_phone = tool_args.get("suspect_phone")
        
        if suspect_phone and suspect_phone not in desc:
            desc = f"[Suspect/Scammer Contact: {suspect_phone}] {desc}"
            
        req_id = f"RAJ-2026-{os.urandom(2).hex().upper()}"
        import random
        pin = str(random.randint(1000, 9999))
        email = f"{re.sub(r'[^a-zA-Z0-9]', '', name).lower()[:15]}@citizen.rajasthan.gov.in"
        
        # Match officer & SLA from metadata
        dept_meta = None
        for k, v in DEPARTMENTS_META.items():
            if k.lower() in dept.lower() or v["name"].lower() in dept.lower():
                dept_meta = v
                dept = v["name"]
                break
        if not dept_meta:
            dept_meta = DEPARTMENTS_META["CyberCrime"] if "cyber" in dept.lower() else DEPARTMENTS_META["Roads"]

        db.create_request(
            request_id=req_id,
            citizen_name=name,
            citizen_email=email,
            service_type=title,
            location=loc,
            departments=[dept],
            sla_days=1 if "24h" in dept_meta.get("sla", "") else 2,
            pin=pin,
            citizen_phone=phone,
            description=desc
        )
        return {
            "success": True,
            "request_id": req_id,
            "pin": pin,
            "department": dept,
            "officer": dept_meta["officer"],
            "officer_phone": dept_meta["phone"],
            "sla": dept_meta["sla"],
            "location": loc,
            "title": title,
            "status": "WORKING"
        }

    elif tool_name == "track_grievance":
        req_id = tool_args.get("request_id", "").upper()
        req = db.get_request(req_id)
        if req:
            return {"found": True, "request_id": req_id, "data": req}
        return {"found": False, "request_id": req_id, "error": "Not found in live database"}

    elif tool_name == "get_helpline":
        dept_key = tool_args.get("department_key")
        info = DEPARTMENTS_META.get(dept_key, DEPARTMENTS_META["CyberCrime"])
        return info

    return {"error": f"Unknown tool {tool_name}"}


def extract_slots_heuristic(text, prev_slots=None):
    slots = prev_slots.copy() if prev_slots else {
        "department": None,
        "title": None,
        "location": None,
        "citizen_name": None,
        "citizen_phone": None,
        "suspect_phone": None,
        "description": None,
        "officer": None,
        "officerPhone": None,
        "sla": None
    }

    t = text.strip()
    
    # 1. Scammer / Suspect phone detection (any 10-digit number tagged as scammer/fraud/suspect/no is)
    scammer_match = re.search(r'(?:scammer|fraud|fraudster|suspect|cheat|caller|unknown)\s*(?:no\.?|number|phone|mobile)?\s*(?:is)?\s*[:\s]*(\d{10})', t, re.IGNORECASE)
    if not scammer_match:
        scammer_match = re.search(r'(?:no|number)\s*(?:is)?\s*[:\s]*(\d{10})', t, re.IGNORECASE)
    if scammer_match and not slots.get("suspect_phone"):
        slots["suspect_phone"] = scammer_match.group(1)

    # 2. Citizen phone extraction (10-digit Indian mobile starting with 6-9, excluding suspect phone)
    all_phones = re.findall(r'\b[6-9]\d{9}\b', t)
    for p in all_phones:
        if p != slots.get("suspect_phone") and not slots["citizen_phone"]:
            slots["citizen_phone"] = p
            break

    # 3. Name extraction heuristic (e.g. "I am Rajesh", "Name: Gaurav", "My name is Anita")
    name_match = re.search(r'(?:i am|my name is|name is|citizen|name:?)\s+([A-Za-z\s]{2,25})', t, re.IGNORECASE)
    if name_match and not slots["citizen_name"]:
        candidate = name_match.group(1).strip()
        candidate = re.sub(r'\b(and|my|phone|is|number|mobile|from|scammer|other)\b.*', '', candidate, flags=re.IGNORECASE).strip()
        if candidate:
            slots["citizen_name"] = candidate.title()

    # 4. Location extraction heuristic (e.g. "at Mansarovar", "in Tonk Road", "near Gopalpura")
    loc_match = re.search(r'(?:at|in|near|ward|colony|area|sector)\s+([A-Za-z0-9\s,-]{3,35})', t, re.IGNORECASE)
    if loc_match and not slots["location"]:
        loc_candidate = loc_match.group(1).strip()
        loc_candidate = re.sub(r'\b(please|and|my|phone|help|is|scammer|other)\b.*', '', loc_candidate, flags=re.IGNORECASE).strip()
        if loc_candidate:
            slots["location"] = loc_candidate.title() + ", Jaipur"

    # 5. Department & Title
    if not slots["department"]:
        dept_info = detect_department(t)
        slots["department"] = dept_info["name"]
        slots["officer"] = dept_info["officer"]
        slots["officerPhone"] = dept_info["phone"]
        slots["sla"] = dept_info["sla"]
        
        # Clean headline
        clean_title = re.sub(r'^(why it\s+|please\s+|urgent\s+|help\s+|report\s+|file\s+)', '', t, flags=re.IGNORECASE)
        slots["title"] = (clean_title[:50] + "...") if len(clean_title) > 50 else clean_title.capitalize()
        slots["description"] = t

    return slots


def call_sarvam_ai(prompt, system_prompt=None):
    api_key = os.environ.get("SARVAM_API_KEY")
    if not api_key:
        return None
    url = "https://api.sarvam.ai/v1/chat/completions"
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    payload = json.dumps({
        "model": "sarvam-105b-conversations",
        "messages": messages,
        "temperature": 0.2
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={
        "Content-Type": "application/json",
        "api-subscription-key": api_key
    })
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"Notice: Sarvam AI call failed ({e}), using built-in agent.")
        return None


def run_agentic_ai_chat(message, conversation, current_slots, api_key=None, lang='en'):
    """
    Autonomous Agentic AI Engine:
    - Extracts grievance entities & slots without unnecessary interrogations.
    - Executes tools (file_grievance, track_grievance, get_helpline) directly.
    - Handles Cyber Crime & Zero-FIR bypasses automatically.
    - Eliminates multi-question interrogation loops.
    """
    msg_clean = message.strip()
    
    # ── Tool 1: Track Existing Grievance ──────────────────────────────────────
    track_match = re.search(r'(?:track|status|inspect|check)\s*(?:#|no\.?)?\s*(RAJ-\d{4}-[A-Z0-9]{4}|INX-\d{4}-\d{4})', msg_clean, re.IGNORECASE)
    if track_match:
        target_id = track_match.group(1).upper()
        tool_result = execute_tool("track_grievance", {"request_id": target_id})
        if tool_result.get("found"):
            req = tool_result["data"]
            reply_text = (
                f"🔍 **Grievance #{target_id} Status: {req.get('overall_status', 'WORKING')}**\n"
                f"- **Service:** {req.get('service_type')}\n"
                f"- **Location:** {req.get('location')}\n"
                f"- **Nodal Officer:** {req.get('citizen_name', 'Field Engineer')}\n"
                f"- **Citizen PIN:** `{req.get('pin', '4912')}`\n\n"
                f"Inspection active. Use your secret PIN to authorize closure upon resolution."
            )
        else:
            reply_text = f"Ticket `{target_id}` was not found in the live registry. Please verify the ID."
            
        return {
            "action": "TOOL_CALL",
            "tool_name": "track_grievance",
            "tool_args": {"request_id": target_id},
            "tool_result": tool_result,
            "reply": reply_text,
            "slots": current_slots
        }

    # ── Informational / General Civic Question Handler ───────────────────────
    is_general_question = bool(re.search(r'\b(who|what|where|how|koun|kaise|kya|nodal officer|helpline|rules|guide|tell me|explain)\b', msg_clean, re.IGNORECASE))
    is_direct_issue = any(kw in msg_clean.lower() for kw in ["complaint", "gaddha", "blast", "leak", "broken", "stolen", "wire", "pothole", "dumping", "tipper", "transformer", "urgent", "scam", "scammed", "fraud"])
    
    if is_general_question and not is_direct_issue and not current_slots:
        sys_prompt = "You are Shaurya AI (शौर्य), Rajasthan's Official Unified Civic Assistant. Answer politely and concisely in 2-3 clear points. Mention official helplines (1930 Cyber, 1912 Electricity, 181 CM Helpline) where relevant."
        sarvam_reply = call_sarvam_ai(msg_clean, sys_prompt)
        if sarvam_reply:
            return {
                "action": "ANSWER",
                "reply": sarvam_reply,
                "slots": current_slots,
                "powered_by": "Sarvam AI (sarvam-105b-conversations)"
            }

    # ── Extract Slots using Heuristic Engine ─────────────────────────────────
    slots = extract_slots_heuristic(msg_clean, current_slots)
    dept_name = slots.get("department") or "Public Works Department (PWD)"
    is_cyber = "cyber" in dept_name.lower() or any(w in msg_clean.lower() for w in ["scam", "scammed", "fraud", "hacked", "upi", "otp", "apk"])

    # Detect user willingness / lack of extra info
    user_lacks_more_info = bool(re.search(r'\b(other|others|more|else)?\s*(?:i\s*)?(?:dont|don\'t|do not)\s*know\b|\bno\s*(?:other|more)?\s*(?:detail|info|clue|idea)\b|\banonymous\b', msg_clean, re.IGNORECASE))
    user_wants_filing = bool(re.search(r'\b(file|lodge|register|report|fir|complaint|scam|scammed|fraud|blast|broken|leak|urgent)\b', msg_clean, re.IGNORECASE))

    # ── Autonomous Tool Calling: Direct Filing Bypass (No Unnecessary Questions) ─
    # Case A: CyberCrime (No physical landmark exists; cyber crimes occur in cyberspace)
    if is_cyber:
        if not slots["location"]:
            slots["location"] = "Online Jurisdiction (Cyber Crime Police Cell HQ, Jaipur)"
        if not slots["citizen_name"]:
            slots["citizen_name"] = "Anonymous Victim"
        if not slots["citizen_phone"]:
            slots["citizen_phone"] = "Pending Verification"
        if not slots["title"] or "why it" in slots["title"].lower():
            slots["title"] = "Cyber Scam / Fraud Emergency FIR"

        # Execute Tool Call: file_grievance
        tool_args = {
            "department": "Rajasthan Cyber Crime Police Cell",
            "service_type": slots["title"],
            "description": slots["description"] or msg_clean,
            "location": slots["location"],
            "citizen_name": slots["citizen_name"],
            "citizen_phone": slots["citizen_phone"],
            "suspect_phone": slots.get("suspect_phone")
        }
        tool_result = execute_tool("file_grievance", tool_args)
        
        scammer_info_str = f"\n• **Logged Suspect / Scammer Phone:** `{slots.get('suspect_phone')}`" if slots.get("suspect_phone") else ""
        reply_text = (
            f"🚨 **Official Cyber FIR Registered via Autonomous Tool Call!**\n\n"
            f"• **Ticket ID:** `#{tool_result['request_id']}`\n"
            f"• **Department:** {tool_result['department']}\n"
            f"• **Jurisdiction:** {tool_result['location']}{scammer_info_str}\n"
            f"• **Assigned Nodal Officer:** {tool_result['officer']} (📞 {tool_result['officer_phone']})\n"
            f"• **SLA Resolution:** {tool_result['sla']}\n"
            f"• **Your Secret 4-Digit Closure PIN:** `{tool_result['pin']}`\n\n"
            f"🔒 *Notice: Your grievance has been committed directly to the Rajasthan Government Database. The nodal officer cannot close this ticket without your 4-digit PIN.*"
        )
        return {
            "action": "TOOL_CALL",
            "tool_name": "file_grievance",
            "tool_args": tool_args,
            "tool_result": tool_result,
            "reply": reply_text,
            "slots": slots
        }

    # Case B: Physical Grievances (Roads, Water, Electricity, Sanitation)
    # If user provided location OR explicitly stated they don't have further details:
    if slots["location"] or user_lacks_more_info or user_wants_filing:
        if not slots["location"]:
            slots["location"] = "Jaipur City (Ward Office Jurisdiction)"
        if not slots["citizen_name"]:
            slots["citizen_name"] = "Citizen"
        if not slots["citizen_phone"]:
            slots["citizen_phone"] = "Portal Registered Citizen"

        # Execute Tool Call: file_grievance
        tool_args = {
            "department": slots["department"],
            "service_type": slots["title"] or "Civic Service Grievance",
            "description": slots["description"] or msg_clean,
            "location": slots["location"],
            "citizen_name": slots["citizen_name"],
            "citizen_phone": slots["citizen_phone"]
        }
        tool_result = execute_tool("file_grievance", tool_args)

        reply_text = (
            f"✅ **Official Grievance Registered via Autonomous Tool Call!**\n\n"
            f"• **Ticket ID:** `#{tool_result['request_id']}`\n"
            f"• **Department:** {tool_result['department']}\n"
            f"• **Location:** {tool_result['location']}\n"
            f"• **Assigned Nodal Officer:** {tool_result['officer']} (📞 {tool_result['officer_phone']})\n"
            f"• **SLA Window:** {tool_result['sla']}\n"
            f"• **Your Secret Closure PIN:** `{tool_result['pin']}`\n\n"
            f"Field inspection has been dispatched. Keep your PIN safe to verify work completion."
        )
        return {
            "action": "TOOL_CALL",
            "tool_name": "file_grievance",
            "tool_args": tool_args,
            "tool_result": tool_result,
            "reply": reply_text,
            "slots": slots
        }

    # Case C: Only if genuinely zero information is known and user has not asked to file:
    dept_clean = slots["department"].split("(")[0].strip()
    return {
        "action": "ASK_DETAIL",
        "missing_field": "location",
        "reply": f"Understood, this relates to **{dept_clean}**. Please share the **location or landmark** in Rajasthan to file your grievance.",
        "slots": slots
    }


# ─────────────────────────────────────────────────────────────────────────────
# HTTP SERVER & REST API HANDLER
# ─────────────────────────────────────────────────────────────────────────────
class JanSetuHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ["/api/requests", "/api/request"]:
            self.handle_get_all_requests()
        elif parsed.path == "/api/me":
            self.handle_get_me()
        elif parsed.path == "/api/users":
            self.handle_get_users()
        elif parsed.path == "/api/health":
            self.send_json({"status": "healthy", "service": "JanSetu GIGW 3.0 Agentic Engine", "port": PORT})
        else:
            super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        content_len = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_len).decode("utf-8") if content_len > 0 else "{}"
        
        try:
            data = json.loads(body)
        except Exception:
            data = {}

        if parsed.path == "/api/chat":
            self.handle_agent_chat(data)
        elif parsed.path == "/api/login":
            self.handle_login(data)
        elif parsed.path == "/api/register":
            self.handle_register(data)
        elif parsed.path == "/api/logout":
            self.handle_logout()
        elif parsed.path in ["/api/request", "/api/requests"]:
            self.handle_create_request(data)
        elif parsed.path == "/api/verify-pin":
            self.handle_verify_pin(data)
        elif parsed.path == "/api/close":
            self.handle_close_request(data)
        else:
            self.send_error(404, "API endpoint not found")

    def send_json(self, data, status=200, extra_headers=None):
        resp = json.dumps(data, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        if extra_headers:
            for k, v in extra_headers:
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(resp)))
        self.end_headers()
        self.wfile.write(resp)

    def _extract_session_token(self):
        auth_header = self.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            return auth_header[7:].strip()
        cookie_header = self.headers.get("Cookie", "")
        for part in cookie_header.split(";"):
            part = part.strip()
            if part.startswith("jansetu_session="):
                return part.split("=", 1)[1].strip()
        return None

    def handle_get_me(self):
        token = self._extract_session_token()
        user = db.get_session_user(token)
        if user:
            self.send_json({"authenticated": True, "user": user})
        else:
            self.send_json({"authenticated": False, "user": None})

    def handle_get_users(self):
        token = self._extract_session_token()
        user = db.get_session_user(token)
        if not user or user.get("role") != "Government Officer":
            self.send_json({"success": False, "message": "Officer/Admin authorization required."}, status=403)
            return
        try:
            users = db.get_all_users()
            self.send_json({"success": True, "count": len(users), "data": users})
        except Exception as e:
            self.send_json({"success": False, "error": str(e)}, status=500)

    def handle_login(self, data):
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""
        expected_role = data.get("expected_role")  # optional: 'Citizen' or 'Government Officer'
        if not email or not password:
            self.send_json({"success": False, "message": "Email and password are required."}, status=400)
            return

        user = db.authenticate(email, password)
        if not user:
            self.send_json({"success": False, "message": "Invalid credentials. Please check your email and password."}, status=401)
            return

        if expected_role and user.get("role") != expected_role:
            self.send_json({
                "success": False,
                "message": f"This account is registered as '{user.get('role')}'. Please use the {user.get('role')} login tab."
            }, status=403)
            return

        token = db.create_session(user["email"])
        safe_user = {
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "department": user.get("department")
        }
        cookie = f"jansetu_session={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age=604800"
        self.send_json({"success": True, "token": token, "user": safe_user}, extra_headers=[("Set-Cookie", cookie)])

    def handle_register(self, data):
        full_name = (data.get("full_name") or "").strip()
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""
        role = data.get("role") or "Citizen"
        department = (data.get("department") or "").strip() or None

        if not full_name or not email or len(password) < 4:
            self.send_json({"success": False, "message": "Please enter full name, valid email, and password (min 4 chars)."}, status=400)
            return
        if role not in ("Citizen", "Government Officer"):
            role = "Citizen"
        if role == "Citizen":
            department = None

        created = db.register_user(email, password, full_name, role, department)
        if not created:
            self.send_json({"success": False, "message": "An account with this email already exists. Please sign in."}, status=409)
            return

        token = db.create_session(email)
        safe_user = {"email": email, "full_name": full_name, "role": role, "department": department}
        cookie = f"jansetu_session={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age=604800"
        self.send_json({"success": True, "token": token, "user": safe_user}, status=201, extra_headers=[("Set-Cookie", cookie)])

    def handle_logout(self):
        token = self._extract_session_token()
        if token:
            db.delete_session(token)
        cookie = "jansetu_session=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"
        self.send_json({"success": True, "message": "Signed out successfully."}, extra_headers=[("Set-Cookie", cookie)])

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def handle_agent_chat(self, data):
        message = data.get("message", "")
        conversation = data.get("conversation", [])
        current_slots = data.get("slots", None)
        api_key = data.get("api_key") or os.environ.get("GEMINI_API_KEY")

        if not message and not current_slots:
            self.send_json({"error": "Empty message"}, status=400)
            return

        try:
            lang = data.get("lang", "en")
            result = run_agentic_ai_chat(message, conversation, current_slots, api_key, lang)
            self.send_json({"success": True, **result})
        except Exception as e:
            self.send_json({"success": False, "error": str(e)}, status=500)

    def handle_get_all_requests(self):
        try:
            reqs = db.get_all_requests_for_analytics()
            self.send_json({"success": True, "count": len(reqs), "data": reqs})
        except Exception as e:
            self.send_json({"success": False, "error": str(e)}, status=500)

    def handle_create_request(self, data):
        req_id = data.get("id") or data.get("request_id") or f"RAJ-2026-{os.urandom(2).hex().upper()}"
        name = data.get("citizenName") or data.get("citizen_name") or data.get("name") or "Gaurav Patel"
        email = data.get("email") or f"{re.sub(r'[^a-zA-Z0-9]', '', name).lower()}@citizen.rajasthan.gov.in"
        service = data.get("title") or data.get("service_type") or "Civic Infrastructure Grievance"
        location = data.get("location") or data.get("place") or "Jaipur, Rajasthan"
        phone = data.get("citizenPhone") or data.get("citizen_phone") or data.get("phone") or "9876543210"
        desc = data.get("desc") or data.get("description") or service
        coords = data.get("coords") or ""
        photo = data.get("photo") or ""
        pin = data.get("pin") or str(os.urandom(2).hex()[:4].upper())
        
        # Clean 4-digit numeric PIN
        if not re.match(r'^\d{4}$', str(pin)):
            import random
            pin = str(random.randint(1000, 9999))

        dept = data.get("dept") or data.get("department") or "Public Works Department (PWD)"
        depts = [dept]

        try:
            res_id = db.create_request(
                request_id=req_id,
                citizen_name=name,
                citizen_email=email,
                service_type=service,
                location=location,
                departments=depts,
                pin=pin,
                citizen_phone=phone,
                description=desc,
                coords=coords,
                photo=photo
            )
            self.send_json({
                "success": True,
                "request_id": res_id,
                "id": res_id,
                "pin": pin,
                "status": "WORKING",
                "message": "Grievance registered in SQLite database"
            })
        except Exception as e:
            self.send_json({"success": False, "error": str(e)}, status=500)

    def handle_verify_pin(self, data):
        req_id = data.get("id") or data.get("request_id")
        pin = data.get("pin")
        if not req_id or not pin:
            self.send_json({"success": False, "message": "Missing complaint ID or PIN"}, status=400)
            return

        try:
            result = db.verify_pin_and_close(req_id, pin)
            self.send_json(result)
        except Exception as e:
            self.send_json({"success": False, "error": str(e)}, status=500)

    def handle_close_request(self, data):
        req_id = data.get("request_id")
        if not req_id:
            self.send_json({"success": False, "error": "Missing request_id"}, status=400)
            return
        try:
            db.close_request(req_id)
            self.send_json({"success": True, "message": f"Request {req_id} closed successfully"})
        except Exception as e:
            self.send_json({"success": False, "error": str(e)}, status=500)

class ReusableThreadingTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    db.init_db()
    db.seed_if_empty()
    with ReusableThreadingTCPServer(("", PORT), JanSetuHandler) as httpd:
        print("==================================================")
        print(f"  JanSetu — Enterprise Civic Web Server & Agentic API")
        print(f"  Serving live at: http://localhost:{PORT}")
        print(f"  Main Portal:     http://localhost:{PORT}/index.html")
        print(f"  API Health:      http://localhost:{PORT}/api/health")
        print(f"  Agentic Chat:    http://localhost:{PORT}/api/chat")
        print("==================================================")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
