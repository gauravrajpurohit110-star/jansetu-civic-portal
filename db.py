"""
db.py — JanSetu SQLite Database Engine
Non-Syllabus Project (NSP) • Government of Rajasthan Urban Local Bodies

Persistent SQLite backend for cross-departmental service request tracking.
Tables: users, service_requests, department_clearances, audit_logs, attachments
"""

import sqlite3
import os
from datetime import datetime, timedelta
import hashlib

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "govtech_innovexa.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ─── Schema Creation ────────────────────────────────────────────────────────

def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        email TEXT PRIMARY KEY,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('Citizen', 'Government Officer')),
        department TEXT
    );

    CREATE TABLE IF NOT EXISTS service_requests (
        request_id TEXT PRIMARY KEY,
        citizen_name TEXT NOT NULL,
        citizen_email TEXT NOT NULL,
        service_type TEXT NOT NULL,
        location TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        sla_deadline TIMESTAMP NOT NULL,
        overall_status TEXT DEFAULT 'Pending',
        is_closed INTEGER DEFAULT 0,
        FOREIGN KEY(citizen_email) REFERENCES users(email)
    );

    CREATE TABLE IF NOT EXISTS department_clearances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        request_id TEXT NOT NULL,
        department TEXT NOT NULL,
        status TEXT DEFAULT 'Pending',
        reviewed_by TEXT,
        remarks TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(request_id) REFERENCES service_requests(request_id)
    );

    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        request_id TEXT NOT NULL,
        actor_email TEXT NOT NULL,
        actor_role TEXT NOT NULL,
        action TEXT NOT NULL,
        remarks TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(request_id) REFERENCES service_requests(request_id)
    );

    CREATE TABLE IF NOT EXISTS attachments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        request_id TEXT NOT NULL,
        filename TEXT NOT NULL,
        file_type TEXT NOT NULL,
        file_size INTEGER,
        FOREIGN KEY(request_id) REFERENCES service_requests(request_id)
    );

    CREATE TABLE IF NOT EXISTS auth_sessions (
        token TEXT PRIMARY KEY,
        email TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        expires_at TIMESTAMP NOT NULL,
        FOREIGN KEY(email) REFERENCES users(email)
    );
    """)

    # Safe schema migrations for persistent fields
    columns_to_add = [
        ("pin", "TEXT DEFAULT '1234'"),
        ("citizen_phone", "TEXT"),
        ("description", "TEXT"),
        ("department", "TEXT"),
        ("photo", "TEXT"),
        ("coords", "TEXT")
    ]
    for col, col_type in columns_to_add:
        try:
            cur.execute(f"ALTER TABLE service_requests ADD COLUMN {col} {col_type};")
        except Exception:
            pass # Already exists

    # Ensure default admin@gmail.com officer account exists even on existing DBs
    try:
        cur.execute(
            "INSERT OR IGNORE INTO users VALUES (?,?,?,?,?)",
            ("admin@gmail.com", hash_password("admin"), "System Administrator", "Government Officer", "System Admin (All)")
        )
    except Exception:
        pass

    conn.commit()
    conn.close()

# ─── Seed Mock Data ─────────────────────────────────────────────────────────

def seed_if_empty():
    conn = get_conn()
    cur = conn.cursor()

    now = datetime.now()

    # Always ensure default officers & citizens exist (idempotent)
    officers = [
        ("admin@gmail.com", hash_password("admin"), "System Administrator", "Government Officer", "System Admin (All)"),
        ("admin@gov.in", hash_password("admin"), "Dr. Suresh Kumar", "Government Officer", "System Admin (All)"),
        ("zoning@gov.in", hash_password("zoning123"), "Rajesh Sharma", "Government Officer", "Municipal & Zoning"),
        ("fire@gov.in", hash_password("fire123"), "Capt. Vikram Singh", "Government Officer", "Fire & Safety"),
        ("revenue@gov.in", hash_password("revenue123"), "Anita Meena", "Government Officer", "Revenue & Land"),
        ("water@gov.in", hash_password("water123"), "Priya Verma", "Government Officer", "Water & Utilities"),
        ("tax@gov.in", hash_password("tax123"), "Manoj Gupta", "Government Officer", "Tax Authority"),
    ]
    citizens = [
        ("gaurav@gov.in", hash_password("citizen"), "Gaurav Patel", "Citizen", None),
        ("demo@citizen.in", hash_password("demo"), "Ramesh Kumar", "Citizen", None),
    ]
    cur.executemany("INSERT OR IGNORE INTO users VALUES (?,?,?,?,?)", officers + citizens)

    req_count = cur.execute("SELECT COUNT(*) FROM service_requests").fetchone()[0]
    if req_count > 0:
        conn.commit()
        conn.close()
        return

    # --- Service Requests ---
    requests = [
        # 1. Partially approved, nearing SLA
        ("INX-2026-1024", "Ramesh Kumar", "demo@citizen.in",
         "Commercial Shop License (Malviya Nagar)",
         "Plot 42, Malviya Nagar Industrial Area, Jaipur",
         (now - timedelta(days=4)).isoformat(),
         (now + timedelta(days=1)).isoformat(),
         "In Scrutiny", 0),
        # 2. Fully approved
        ("INX-2026-1088", "Sunita Devi", "demo@citizen.in",
         "Multi-Specialty Hospital NOC",
         "Block D, Sitapura Industrial Zone, Jaipur",
         (now - timedelta(days=12)).isoformat(),
         (now - timedelta(days=2)).isoformat(),
         "Approved", 1),
        # 3. SLA Breached — stuck in Revenue
        ("INX-2026-1105", "Gaurav Patel", "gaurav@gov.in",
         "Residential Layout Approval (Mansarovar)",
         "Sector 9, Mansarovar Extension, Jaipur",
         (now - timedelta(days=8)).isoformat(),
         (now - timedelta(days=1)).isoformat(),
         "SLA Breached", 0),
        # 4. Rejected by Fire
        ("INX-2026-1142", "Vikrant Agarwal", "demo@citizen.in",
         "Petrol Pump Fuel Outlet Clearance",
         "NH-48, Ajmer Road, Jaipur",
         (now - timedelta(days=6)).isoformat(),
         (now + timedelta(days=4)).isoformat(),
         "Rejected", 1),
    ]
    cur.executemany(
        "INSERT INTO service_requests (request_id, citizen_name, citizen_email, service_type, location, created_at, sla_deadline, overall_status, is_closed) VALUES (?,?,?,?,?,?,?,?,?)", requests
    )

    # --- Department Clearances ---
    clearances = [
        # INX-2026-1024: Zoning Approved, Fire Approved, Tax Pending
        ("INX-2026-1024", "Municipal & Zoning", "Approved", "zoning@gov.in", "Zoning plan verified. Compliant.", (now - timedelta(days=3)).isoformat()),
        ("INX-2026-1024", "Fire & Safety", "Approved", "fire@gov.in", "Fire exits adequate. NOC granted.", (now - timedelta(days=2)).isoformat()),
        ("INX-2026-1024", "Tax Authority", "Pending", None, None, now.isoformat()),

        # INX-2026-1088: All 4 departments approved
        ("INX-2026-1088", "Municipal & Zoning", "Approved", "zoning@gov.in", "Hospital zoning compliant.", (now - timedelta(days=10)).isoformat()),
        ("INX-2026-1088", "Fire & Safety", "Approved", "fire@gov.in", "Fire safety systems verified.", (now - timedelta(days=8)).isoformat()),
        ("INX-2026-1088", "Water & Utilities", "Approved", "water@gov.in", "Water and drainage capacity confirmed.", (now - timedelta(days=6)).isoformat()),
        ("INX-2026-1088", "Revenue & Land", "Approved", "revenue@gov.in", "Land title clear. No encumbrances.", (now - timedelta(days=4)).isoformat()),

        # INX-2026-1105: Municipal done, Revenue stuck (SLA breached)
        ("INX-2026-1105", "Municipal & Zoning", "Approved", "zoning@gov.in", "Layout plan compliant.", (now - timedelta(days=6)).isoformat()),
        ("INX-2026-1105", "Revenue & Land", "Pending", None, None, (now - timedelta(days=5)).isoformat()),
        ("INX-2026-1105", "Water & Utilities", "Pending", None, None, now.isoformat()),

        # INX-2026-1142: Zoning OK, Fire Rejected
        ("INX-2026-1142", "Municipal & Zoning", "Approved", "zoning@gov.in", "Site zoning appropriate for fuel outlet.", (now - timedelta(days=5)).isoformat()),
        ("INX-2026-1142", "Fire & Safety", "Rejected", "fire@gov.in", "Access road width 3.2m — minimum 6m required for fuel outlets. REJECTED.", (now - timedelta(days=3)).isoformat()),
        ("INX-2026-1142", "Revenue & Land", "Pending", None, None, now.isoformat()),
    ]
    for c in clearances:
        cur.execute(
            "INSERT INTO department_clearances (request_id, department, status, reviewed_by, remarks, updated_at) VALUES (?,?,?,?,?,?)", c
        )

    # --- Audit Logs ---
    audit_entries = [
        ("INX-2026-1024", "demo@citizen.in", "Citizen", "Application Filed", "Commercial shop license application submitted.", (now - timedelta(days=4)).isoformat()),
        ("INX-2026-1024", "zoning@gov.in", "Government Officer", "NOC Granted — Municipal & Zoning", "Zoning plan verified and compliant.", (now - timedelta(days=3)).isoformat()),
        ("INX-2026-1024", "fire@gov.in", "Government Officer", "NOC Granted — Fire & Safety", "Fire exits adequate.", (now - timedelta(days=2)).isoformat()),

        ("INX-2026-1088", "demo@citizen.in", "Citizen", "Application Filed", "Hospital NOC application submitted.", (now - timedelta(days=12)).isoformat()),
        ("INX-2026-1088", "zoning@gov.in", "Government Officer", "NOC Granted — Municipal & Zoning", "Hospital zoning compliant.", (now - timedelta(days=10)).isoformat()),
        ("INX-2026-1088", "fire@gov.in", "Government Officer", "NOC Granted — Fire & Safety", "Fire safety systems verified.", (now - timedelta(days=8)).isoformat()),
        ("INX-2026-1088", "water@gov.in", "Government Officer", "NOC Granted — Water & Utilities", "Water and drainage capacity confirmed.", (now - timedelta(days=6)).isoformat()),
        ("INX-2026-1088", "revenue@gov.in", "Government Officer", "NOC Granted — Revenue & Land", "Land title clear.", (now - timedelta(days=4)).isoformat()),

        ("INX-2026-1105", "gaurav@gov.in", "Citizen", "Application Filed", "Residential layout approval submitted.", (now - timedelta(days=8)).isoformat()),
        ("INX-2026-1105", "zoning@gov.in", "Government Officer", "NOC Granted — Municipal & Zoning", "Layout plan compliant.", (now - timedelta(days=6)).isoformat()),

        ("INX-2026-1142", "demo@citizen.in", "Citizen", "Application Filed", "Petrol pump clearance application submitted.", (now - timedelta(days=6)).isoformat()),
        ("INX-2026-1142", "zoning@gov.in", "Government Officer", "NOC Granted — Municipal & Zoning", "Site zoning appropriate.", (now - timedelta(days=5)).isoformat()),
        ("INX-2026-1142", "fire@gov.in", "Government Officer", "Clearance REJECTED — Fire & Safety", "Access road width insufficient. REJECTED.", (now - timedelta(days=3)).isoformat()),
    ]
    for a in audit_entries:
        cur.execute(
            "INSERT INTO audit_logs (request_id, actor_email, actor_role, action, remarks, timestamp) VALUES (?,?,?,?,?,?)", a
        )


    # Safe schema migrations for persistent fields
    columns_to_add = [
        ("pin", "TEXT DEFAULT '1234'"),
        ("citizen_phone", "TEXT"),
        ("description", "TEXT"),
        ("department", "TEXT"),
        ("photo", "TEXT"),
        ("coords", "TEXT")
    ]
    for col, col_type in columns_to_add:
        try:
            cur.execute(f"ALTER TABLE service_requests ADD COLUMN {col} {col_type};")
        except Exception:
            pass # Already exists

    conn.commit()
    conn.close()

# ─── Query Helpers ──────────────────────────────────────────────────────────

def authenticate(email, password):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM users WHERE email = ? AND password_hash = ?",
        (email, hash_password(password))
    ).fetchone()
    conn.close()
    return dict(row) if row else None

def get_user(email):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return dict(row) if row else None

def register_user(email, password, full_name, role, department=None):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO users VALUES (?,?,?,?,?)",
            (email, hash_password(password), full_name, role, department)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False

def create_session(email, days_valid=7):
    import secrets
    token = secrets.token_urlsafe(32)
    conn = get_conn()
    now = datetime.now()
    expires = (now + timedelta(days=days_valid)).isoformat()
    conn.execute(
        "INSERT INTO auth_sessions (token, email, created_at, expires_at) VALUES (?,?,?,?)",
        (token, email, now.isoformat(), expires)
    )
    conn.commit()
    conn.close()
    return token

def get_session_user(token):
    if not token:
        return None
    conn = get_conn()
    row = conn.execute(
        """SELECT u.email, u.full_name, u.role, u.department, s.expires_at
           FROM auth_sessions s
           JOIN users u ON u.email = s.email
           WHERE s.token = ?""",
        (token,)
    ).fetchone()
    conn.close()
    if not row:
        return None
    data = dict(row)
    try:
        if datetime.fromisoformat(data["expires_at"]) < datetime.now():
            delete_session(token)
            return None
    except Exception:
        pass
    return {
        "email": data["email"],
        "full_name": data["full_name"],
        "role": data["role"],
        "department": data["department"]
    }

def delete_session(token):
    if not token:
        return
    conn = get_conn()
    conn.execute("DELETE FROM auth_sessions WHERE token = ?", (token,))
    conn.commit()
    conn.close()

def get_all_users():
    conn = get_conn()
    rows = conn.execute("SELECT email, full_name, role, department FROM users ORDER BY role DESC, full_name ASC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def create_request(request_id, citizen_name, citizen_email, service_type, location, departments, sla_days=5, pin='1234', citizen_phone='', description='', coords='', photo=''):
    conn = get_conn()
    now = datetime.now()
    sla_deadline = now + timedelta(days=sla_days)
    
    # Ensure citizen user exists in users table (foreign key requirement)
    conn.execute(
        "INSERT OR IGNORE INTO users (email, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
        (citizen_email, hash_password("citizen_guest"), citizen_name, "Citizen")
    )

    primary_dept = departments[0] if departments else "Public Works Department (PWD)"

    conn.execute(
        """INSERT INTO service_requests 
        (request_id, citizen_name, citizen_email, service_type, location, created_at, sla_deadline, overall_status, is_closed, pin, citizen_phone, description, department, photo, coords)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (request_id, citizen_name, citizen_email, service_type, location,
         now.isoformat(), sla_deadline.isoformat(), "WORKING", 0, pin, citizen_phone, description, primary_dept, photo, coords)
    )
    for dept in departments:
        conn.execute(
            "INSERT INTO department_clearances (request_id, department, status, updated_at) VALUES (?,?,?,?)",
            (request_id, dept, "Pending", now.isoformat())
        )
    conn.execute(
        "INSERT INTO audit_logs (request_id, actor_email, actor_role, action, remarks, timestamp) VALUES (?,?,?,?,?,?)",
        (request_id, citizen_email, "Citizen", "Application Filed",
         f"New {service_type} grievance submitted. Closure PIN: {pin}", now.isoformat())
    )
    conn.commit()
    conn.close()
    return request_id

def verify_pin_and_close(request_id, pin):
    conn = get_conn()
    cur = conn.cursor()
    row = cur.execute("SELECT pin, overall_status FROM service_requests WHERE request_id = ?", (request_id,)).fetchone()
    if not row:
        conn.close()
        return {"success": False, "message": "Grievance ID not found in Rajasthan Civic Registry."}
    
    if str(row['pin']).strip() != str(pin).strip():
        conn.close()
        return {"success": False, "message": "Invalid 4-digit PIN. Only the filing citizen can authorize resolution."}
    
    now = datetime.now().isoformat()
    cur.execute("UPDATE service_requests SET is_closed = 1, overall_status = 'RESOLVED' WHERE request_id = ?", (request_id,))
    cur.execute("UPDATE department_clearances SET status = 'Approved', updated_at = ? WHERE request_id = ?", (now, request_id))
    cur.execute(
        "INSERT INTO audit_logs (request_id, actor_email, actor_role, action, remarks, timestamp) VALUES (?,?,?,?,?,?)",
        (request_id, "citizen@auth.pin", "Citizen", "Citizen Verified Closure", f"Grievance resolved and verified with 4-digit PIN {pin}", now)
    )
    conn.commit()
    conn.close()
    return {"success": True, "status": "RESOLVED", "message": f"Grievance #{request_id} successfully verified and closed with citizen PIN!"}

def get_request(request_id):
    conn = get_conn()
    req = conn.execute("SELECT * FROM service_requests WHERE request_id = ?", (request_id,)).fetchone()
    if not req:
        conn.close()
        return None
    req = dict(req)
    req['departments'] = [dict(r) for r in conn.execute(
        "SELECT * FROM department_clearances WHERE request_id = ? ORDER BY id", (request_id,)
    ).fetchall()]
    req['audit'] = [dict(r) for r in conn.execute(
        "SELECT * FROM audit_logs WHERE request_id = ? ORDER BY timestamp DESC", (request_id,)
    ).fetchall()]
    conn.close()
    return req

def get_citizen_requests(email):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM service_requests WHERE citizen_email = ? ORDER BY created_at DESC", (email,)
    ).fetchall()
    results = []
    for row in rows:
        r = dict(row)
        r['departments'] = [dict(d) for d in conn.execute(
            "SELECT * FROM department_clearances WHERE request_id = ?", (r['request_id'],)
        ).fetchall()]
        results.append(r)
    conn.close()
    return results

def get_officer_queue(department):
    conn = get_conn()
    if department == "System Admin (All)":
        rows = conn.execute(
            "SELECT * FROM service_requests WHERE is_closed = 0 ORDER BY created_at DESC"
        ).fetchall()
    else:
        req_ids = conn.execute(
            "SELECT DISTINCT request_id FROM department_clearances WHERE department = ?", (department,)
        ).fetchall()
        ids = [r['request_id'] for r in req_ids]
        if not ids:
            conn.close()
            return []
        placeholders = ','.join('?' * len(ids))
        rows = conn.execute(
            f"SELECT * FROM service_requests WHERE request_id IN ({placeholders}) AND is_closed = 0 ORDER BY created_at DESC", ids
        ).fetchall()

    results = []
    for row in rows:
        r = dict(row)
        r['departments'] = [dict(d) for d in conn.execute(
            "SELECT * FROM department_clearances WHERE request_id = ?", (r['request_id'],)
        ).fetchall()]
        results.append(r)
    conn.close()
    return results

def update_clearance(request_id, department, new_status, officer_email, remarks):
    conn = get_conn()
    now = datetime.now()
    conn.execute(
        "UPDATE department_clearances SET status=?, reviewed_by=?, remarks=?, updated_at=? WHERE request_id=? AND department=?",
        (new_status, officer_email, remarks, now.isoformat(), request_id, department)
    )
    action_label = f"NOC Granted — {department}" if new_status == "Approved" else f"Clearance REJECTED — {department}" if new_status == "Rejected" else f"Under Review — {department}"
    conn.execute(
        "INSERT INTO audit_logs (request_id, actor_email, actor_role, action, remarks, timestamp) VALUES (?,?,?,?,?,?)",
        (request_id, officer_email, "Government Officer", action_label, remarks, now.isoformat())
    )

    # Recalculate overall status
    depts = conn.execute(
        "SELECT status FROM department_clearances WHERE request_id = ?", (request_id,)
    ).fetchall()
    statuses = [d['status'] for d in depts]
    if all(s == "Approved" for s in statuses):
        overall = "Approved"
    elif "Rejected" in statuses:
        overall = "Rejected"
    elif any(s == "In Progress" for s in statuses):
        overall = "In Scrutiny"
    else:
        overall = "Pending"

    conn.execute("UPDATE service_requests SET overall_status=? WHERE request_id=?", (overall, request_id))

    # Safe schema migrations for persistent fields
    columns_to_add = [
        ("pin", "TEXT DEFAULT '1234'"),
        ("citizen_phone", "TEXT"),
        ("description", "TEXT"),
        ("department", "TEXT"),
        ("photo", "TEXT"),
        ("coords", "TEXT")
    ]
    for col, col_type in columns_to_add:
        try:
            cur.execute(f"ALTER TABLE service_requests ADD COLUMN {col} {col_type};")
        except Exception:
            pass # Already exists

    conn.commit()
    conn.close()

def close_request(request_id):
    conn = get_conn()
    conn.execute("UPDATE service_requests SET is_closed=1 WHERE request_id=?", (request_id,))

    # Safe schema migrations for persistent fields
    columns_to_add = [
        ("pin", "TEXT DEFAULT '1234'"),
        ("citizen_phone", "TEXT"),
        ("description", "TEXT"),
        ("department", "TEXT"),
        ("photo", "TEXT"),
        ("coords", "TEXT")
    ]
    for col, col_type in columns_to_add:
        try:
            cur.execute(f"ALTER TABLE service_requests ADD COLUMN {col} {col_type};")
        except Exception:
            pass # Already exists

    conn.commit()
    conn.close()

def get_all_requests_for_analytics():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM service_requests ORDER BY created_at DESC").fetchall()
    results = []
    for row in rows:
        r = dict(row)
        r['departments'] = [dict(d) for d in conn.execute(
            "SELECT * FROM department_clearances WHERE request_id = ?", (r['request_id'],)
        ).fetchall()]
        # Map fields for JanSetu frontend compatibility
        r['id'] = r['request_id']
        r['title'] = r['service_type']
        r['place'] = r['location']
        r['dept'] = r.get('department') or (r['departments'][0]['department'] if r['departments'] else 'General Administration')
        r['status'] = 'RESOLVED' if r.get('is_closed') else (r.get('overall_status') or 'WORKING')
        r['pin'] = r.get('pin') or '4912'
        
        # Officer mapping based on department
        dept_str = str(r['dept']).lower()
        if 'electric' in dept_str or 'jvvnl' in dept_str:
            r['officer'] = 'Er. Rajesh Sharma (EE)'
            r['officerPhone'] = '1912'
        elif 'road' in dept_str or 'pwd' in dept_str:
            r['officer'] = 'Er. Vikramaditya Rathore (SE)'
            r['officerPhone'] = '1800-180-6127'
        elif 'cyber' in dept_str or 'police' in dept_str:
            r['officer'] = 'SP Ananya Sen, IPS'
            r['officerPhone'] = '1930'
        elif 'sanitat' in dept_str or 'waste' in dept_str or 'nigam' in dept_str:
            r['officer'] = 'Dr. Rameshwar Meena (CMHO)'
            r['officerPhone'] = '1800-180-2345'
        elif 'water' in dept_str or 'phed' in dept_str:
            r['officer'] = 'Er. Sunita Choudhary (SE)'
            r['officerPhone'] = '181'
        elif 'health' in dept_str or 'hospital' in dept_str:
            r['officer'] = 'Dr. Arvind Singhal (CMHO-I)'
            r['officerPhone'] = '108 / 104'
        elif 'transport' in dept_str or 'bus' in dept_str:
            r['officer'] = 'Shri Devendra Bishnoi (RTO)'
            r['officerPhone'] = '1800-2000-103'
        elif 'food' in dept_str or 'ration' in dept_str:
            r['officer'] = 'Smt. Kavita Sharma (DSO)'
            r['officerPhone'] = '1967'
        else:
            r['officer'] = 'Dr. Suresh Kumar (Admin)'
            r['officerPhone'] = '181'

        results.append(r)
    conn.close()
    return results

# ─── Initialize on import ───────────────────────────────────────────────────

init_db()
seed_if_empty()
