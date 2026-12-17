import csv
import html
import io
from datetime import datetime
from flask import Flask, request, redirect, session, render_template_string, Response
import mysql.connector

app = Flask(__name__)
app.secret_key = "hospital_management_pro_secret_key"

# CHANGE ONLY YOUR MYSQL PASSWORD IF NEEDED
PASSWORD = "Kanish@2007"


def db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=PASSWORD,
        database="hospital_db",
    )


TABLES = {
    "departments": ["dept_name", "floor_no"],
    "doctors": ["doctor_name", "specialization", "consultation_fee", "phone", "dept_id"],
    "patients": ["patient_name", "age", "gender", "phone", "city"],
    "appointments": ["patient_id", "doctor_id", "appointment_date", "status"],
    "bills": ["receipt_no", "patient_id", "doctor_id", "service_notes", "amount", "payment_status", "bill_date"],
}

IDS = {
    "departments": "dept_id",
    "doctors": "doctor_id",
    "patients": "patient_id",
    "appointments": "appointment_id",
    "bills": "bill_id",
}

STYLE = """
<style>
:root {
    --primary: #0f4c81;
    --primary-dark: #093256;
    --accent: #0ea5e9;
    --bg: #f1f5f9;
    --card: #ffffff;
    --text: #0f172a;
    --muted: #64748b;
    --border: #e2e8f0;
    --success-bg: #dcfce7;
    --success-fg: #166534;
    --warn-bg: #fef9c3;
    --warn-fg: #854d0e;
    --danger-bg: #fee2e2;
    --danger-fg: #991b1b;
    --info-bg: #e0f2fe;
    --info-fg: #075985;
}
* { box-sizing: border-box; }
body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: var(--bg);
    margin: 0;
    padding: 20px;
    color: var(--text);
}
.container {
    background: var(--card);
    padding: 26px 30px;
    border-radius: 14px;
    max-width: 1260px;
    margin: auto;
    box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
    border: 1px solid var(--border);
}
.topbar {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding-bottom: 16px;
    margin-bottom: 20px;
    border-bottom: 2px solid var(--border);
}
.brand {
    font-size: 21px;
    font-weight: 800;
    color: var(--primary);
    display: flex;
    align-items: center;
    gap: 8px;
}
.brand small {
    font-size: 11px;
    font-weight: 700;
    background: var(--info-bg);
    color: var(--info-fg);
    padding: 3px 8px;
    border-radius: 999px;
}
.nav {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
}
.nav a {
    text-decoration: none;
    color: var(--text);
    font-weight: 600;
    font-size: 13.5px;
    padding: 7px 12px;
    border-radius: 8px;
    transition: 0.15s;
}
.nav a:hover, .nav a.active {
    background: var(--primary);
    color: white;
}
.nav a.logout {
    color: var(--danger-fg);
    background: var(--danger-bg);
}
.nav a.logout:hover {
    background: #dc2626;
    color: white;
}
h1, h2, h3 {
    margin-top: 0;
    color: var(--primary-dark);
}
.center { text-align: center; }
.muted { color: var(--muted); font-size: 13px; }
input, select, button {
    padding: 9px 12px;
    margin: 4px;
    border-radius: 8px;
    border: 1px solid #cbd5e1;
    font-size: 14px;
    background: white;
}
input:focus, select:focus {
    outline: none;
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.15);
}
button, .btn {
    display: inline-block;
    background: var(--primary);
    color: white;
    border: none;
    cursor: pointer;
    font-weight: 600;
    text-decoration: none;
    padding: 9px 14px;
    border-radius: 8px;
    font-size: 13.5px;
    transition: 0.15s;
}
button:hover, .btn:hover { background: var(--primary-dark); }
.btn-success { background: #15803d; }
.btn-success:hover { background: #166534; }
.btn-outline {
    background: white;
    color: var(--primary);
    border: 1px solid var(--primary);
}
.btn-outline:hover { background: var(--info-bg); }

.kpis {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 14px;
    margin: 18px 0 24px;
}
.kpi {
    background: linear-gradient(180deg, #f8fafc 0%, #ffffff 100%);
    border: 1px solid var(--border);
    border-left: 4px solid var(--primary);
    border-radius: 10px;
    padding: 15px 16px;
}
.kpi.green { border-left-color: #16a34a; }
.kpi.amber { border-left-color: #d97706; }
.kpi.sky { border-left-color: #0284c7; }
.kpi .label { font-size: 12.5px; color: var(--muted); font-weight: 600; }
.kpi .val { font-size: 24px; font-weight: 800; margin-top: 6px; color: var(--text); }
.kpi .sub { font-size: 11.5px; color: var(--muted); margin-top: 4px; }

.grid-2 {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
    gap: 18px;
    margin-bottom: 22px;
}
.panel {
    background: #f8fafc;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px;
}
.bar-row { margin-bottom: 11px; }
.bar-head {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 4px;
}
.bar-track {
    height: 9px;
    background: #e2e8f0;
    border-radius: 999px;
    overflow: hidden;
}
.bar-fill {
    height: 100%;
    background: var(--primary);
    border-radius: 999px;
}
.bar-fill.green { background: #16a34a; }
.bar-fill.amber { background: #d97706; }
.bar-fill.red { background: #dc2626; }

.toolbar {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    background: #f8fafc;
    padding: 12px 14px;
    border-radius: 10px;
    border: 1px solid var(--border);
    margin: 14px 0;
}
.toolbar-left {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
}
.alert {
    padding: 11px 15px;
    border-radius: 8px;
    margin-bottom: 16px;
    font-weight: 600;
    font-size: 14px;
}
.alert-error {
    background: var(--danger-bg);
    color: var(--danger-fg);
    border: 1px solid #fca5a5;
}
.alert-ok {
    background: var(--success-bg);
    color: var(--success-fg);
    border: 1px solid #86efac;
}
.table-wrap { overflow-x: auto; }
table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 8px;
    background: white;
    font-size: 14px;
}
th {
    background: var(--primary);
    color: white;
    padding: 10px 12px;
    text-align: left;
    white-space: nowrap;
}
td {
    border-bottom: 1px solid var(--border);
    padding: 10px 12px;
    vertical-align: middle;
}
tr:hover td { background: #f8fafc; }

.badge {
    display: inline-block;
    padding: 3px 9px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
}
.b-paid, .b-completed { background: var(--success-bg); color: var(--success-fg); }
.b-pending, .b-scheduled { background: var(--warn-bg); color: var(--warn-fg); }
.b-cancelled { background: var(--danger-bg); color: var(--danger-fg); }

.act-link {
    text-decoration: none;
    font-weight: 600;
    font-size: 12.5px;
    margin-right: 8px;
}
.act-edit { color: var(--primary); }
.act-del { color: #dc2626; }
.act-ok { color: #15803d; }

.form-card {
    max-width: 500px;
    margin: 18px auto;
    background: #f8fafc;
    padding: 24px;
    border-radius: 12px;
    border: 1px solid var(--border);
}
.field-group { margin-bottom: 12px; text-align: left; }
.field-group label {
    display: block;
    font-size: 13px;
    font-weight: 700;
    margin-bottom: 4px;
    color: var(--text);
}
.field-group input, .field-group select {
    width: 100%;
    margin: 0;
}
.login-box {
    max-width: 400px;
    margin: 50px auto;
    background: #f8fafc;
    padding: 30px;
    border-radius: 14px;
    border: 1px solid var(--border);
    text-align: center;
}
.login-box input { width: 100%; margin: 8px 0; }
.login-box button { width: 100%; margin-top: 10px; padding: 11px; }

.receipt-box {
    max-width: 720px;
    margin: 12px auto;
    border: 2px solid #cbd5e1;
    border-radius: 12px;
    padding: 26px;
    background: #ffffff;
}
.receipt-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    border-bottom: 2px dashed #cbd5e1;
    padding-bottom: 16px;
    margin-bottom: 18px;
}
.receipt-meta {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 14px;
    margin-bottom: 18px;
    background: #f8fafc;
    padding: 14px;
    border-radius: 8px;
}
.receipt-total {
    text-align: right;
    font-size: 20px;
    font-weight: 800;
    color: var(--primary-dark);
    margin-top: 14px;
    padding-top: 12px;
    border-top: 2px solid #e2e8f0;
}

@media print {
    body { background: white; padding: 0; }
    .container { box-shadow: none; border: none; max-width: 100%; padding: 0; }
    .nav, .toolbar, .no-print, .actions-col { display: none !important; }
    .receipt-box { border: 1px solid #000; }
}
</style>
"""


def esc(val):
    return html.escape("" if val is None else str(val))


def render_shell(content, active="", error_msg=None, notice_msg=None, show_nav=True):
    alerts = ""
    if error_msg:
        alerts += f'<div class="alert alert-error">{esc(error_msg)}</div>'
    if notice_msg:
        alerts += f'<div class="alert alert-ok">{esc(notice_msg)}</div>'

    nav_html = ""
    if show_nav:
        items = [
            ("/dashboard", "Dashboard", "dashboard"),
            ("/table/patients", "Patients", "patients"),
            ("/table/doctors", "Doctors", "doctors"),
            ("/table/departments", "Departments", "departments"),
            ("/table/appointments", "Appointments", "appointments"),
            ("/table/bills", "Bills & Receipts", "bills"),
        ]
        links = "".join(
            f'<a href="{url}" class="{"active" if active == key else ""}">{label}</a>'
            for url, label, key in items
        )
        nav_html = f"""
        <div class="topbar">
            <div class="brand">🏥 MediCare HMS <small>MySQL + Flask</small></div>
            <div class="nav">
                {links}
                <a href="/logout" class="logout">Logout</a>
            </div>
        </div>
        """

    return render_template_string(
        f"{STYLE}<div class='container'>{nav_html}{alerts}{content}</div>"
    )


def get_fk_options(cur):
    cur.execute("SELECT dept_id, dept_name, floor_no FROM departments ORDER BY dept_name")
    depts = cur.fetchall()

    cur.execute("SELECT doctor_id, doctor_name, specialization, consultation_fee FROM doctors ORDER BY doctor_name")
    docs = cur.fetchall()

    cur.execute("SELECT patient_id, patient_name, phone, city FROM patients ORDER BY patient_name")
    pats = cur.fetchall()

    return {"dept_id": depts, "doctor_id": docs, "patient_id": pats}


def render_field_input(field, current_val="", fk_options=None, is_add=False):
    fk_options = fk_options or {}
    val_str = "" if current_val is None else str(current_val)
    label_text = field.replace("_", " ").title()
    required_attr = "" if (is_add and field == "receipt_no") else "required"
    placeholder_txt = "Auto (e.g. RCP-1011) if left blank" if field == "receipt_no" else label_text

    if field == "gender":
        opts = ["Male", "Female", "Other"]
        options_html = "".join(
            f'<option value="{esc(o)}" {"selected" if val_str == o else ""}>{esc(o)}</option>'
            for o in opts
        )
        control = f'<select name="gender" {required_attr}><option value="">-- Select Gender --</option>{options_html}</select>'

    elif field == "status":
        opts = ["Scheduled", "Completed", "Cancelled"]
        options_html = "".join(
            f'<option value="{esc(o)}" {"selected" if val_str == o else ""}>{esc(o)}</option>'
            for o in opts
        )
        control = f'<select name="status" {required_attr}><option value="">-- Select Status --</option>{options_html}</select>'

    elif field == "payment_status":
        opts = ["Pending", "Paid", "Cancelled"]
        options_html = "".join(
            f'<option value="{esc(o)}" {"selected" if val_str == o else ""}>{esc(o)}</option>'
            for o in opts
        )
        control = f'<select name="payment_status" {required_attr}><option value="">-- Select Payment Status --</option>{options_html}</select>'

    elif field == "dept_id" and fk_options.get("dept_id"):
        options_html = "".join(
            f'<option value="{d_id}" {"selected" if str(d_id) == val_str else ""}>{esc(d_name)} (Floor {floor_no})</option>'
            for d_id, d_name, floor_no in fk_options["dept_id"]
        )
        control = f'<select name="dept_id" {required_attr}><option value="">-- Select Department --</option>{options_html}</select>'

    elif field == "doctor_id" and fk_options.get("doctor_id"):
        options_html = "".join(
            f'<option value="{doc_id}" {"selected" if str(doc_id) == val_str else ""}>{esc(doc_name)} — {esc(spec)} (₹{fee})</option>'
            for doc_id, doc_name, spec, fee in fk_options["doctor_id"]
        )
        control = f'<select name="doctor_id" {required_attr}><option value="">-- Select Doctor --</option>{options_html}</select>'

    elif field == "patient_id" and fk_options.get("patient_id"):
        options_html = "".join(
            f'<option value="{p_id}" {"selected" if str(p_id) == val_str else ""}>{esc(p_name)} • {esc(city)} ({esc(phone)})</option>'
            for p_id, p_name, phone, city in fk_options["patient_id"]
        )
        control = f'<select name="patient_id" {required_attr}><option value="">-- Select Patient --</option>{options_html}</select>'

    else:
        if field in ("age", "floor_no"):
            input_type = 'type="number" min="0"'
        elif field in ("amount", "consultation_fee"):
            input_type = 'type="number" step="0.01" min="0"'
        elif field in ("appointment_date", "bill_date"):
            input_type = 'type="date"'
        else:
            input_type = 'type="text"'

        control = (
            f'<input {input_type} name="{esc(field)}" '
            f'placeholder="{esc(placeholder_txt)}" value="{esc(val_str)}" {required_attr}>'
        )

    return f'<div class="field-group"><label>{esc(label_text)}</label>{control}</div>'


def status_badge(val):
    s = str(val or "").strip()
    low = s.lower()
    cls = "b-scheduled"
    if low in ("paid", "completed"):
        cls = "b-paid"
    elif low == "cancelled":
        cls = "b-cancelled"
    elif low == "pending":
        cls = "b-pending"
    return f'<span class="badge {cls}">{esc(s)}</span>'


@app.route("/", methods=["GET", "POST"])
def login():
    error_msg = None
    if request.method == "POST":
        if (
            request.form.get("username") == "admin"
            and request.form.get("password") == "admin123"
        ):
            session["admin"] = True
            return redirect("/dashboard")
        error_msg = "Invalid username or password. Default: admin / admin123"

    content = """
    <div class="login-box">
        <h2>🏥 Hospital Management System</h2>
        <p class="muted">Admin Portal Login</p>
        <form method="post">
            <input type="text" name="username" placeholder="Username" required>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Sign In to Dashboard</button>
        </form>
    </div>
    """
    return render_shell(content, error_msg=error_msg, show_nav=False)


@app.route("/dashboard")
def dashboard():
    if not session.get("admin"):
        return redirect("/")

    notice = session.pop("notice", None)
    con = db()
    cur = con.cursor()

    cur.execute("SELECT COUNT(*) FROM departments")
    dept_cnt = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM doctors")
    doc_cnt = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM patients")
    pat_cnt = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM appointments")
    appt_cnt = cur.fetchone()[0]

    cur.execute("SELECT COALESCE(SUM(amount), 0) FROM bills WHERE payment_status = 'Paid'")
    paid_sum = float(cur.fetchone()[0] or 0)

    cur.execute("SELECT COALESCE(SUM(amount), 0) FROM bills WHERE payment_status = 'Pending'")
    pending_sum = float(cur.fetchone()[0] or 0)

    cur.execute("""
        SELECT COALESCE(dp.dept_name, 'Unassigned') AS dept_name, COUNT(d.doctor_id) AS cnt
        FROM departments dp
        LEFT JOIN doctors d ON dp.dept_id = d.dept_id
        GROUP BY dp.dept_id, dp.dept_name
        ORDER BY cnt DESC, dp.dept_name ASC
    """)
    dept_stats = cur.fetchall()

    cur.execute("SELECT status, COUNT(*) AS cnt FROM appointments GROUP BY status")
    appt_stats = cur.fetchall()

    cur.execute("""
        SELECT a.appointment_id, p.patient_id, p.patient_name, d.doctor_name, a.appointment_date, a.status
        FROM appointments a
        LEFT JOIN patients p ON a.patient_id = p.patient_id
        LEFT JOIN doctors d ON a.doctor_id = d.doctor_id
        ORDER BY a.appointment_date DESC, a.appointment_id DESC
        LIMIT 5
    """)
    recent_appts = cur.fetchall()

    cur.close()
    con.close()

    max_dept = max([r[1] for r in dept_stats] or [1])
    dept_bars = ""
    for d_name, cnt in dept_stats:
        pct = int((cnt / max_dept) * 100) if max_dept else 0
        dept_bars += f"""
        <div class="bar-row">
            <div class="bar-head"><span>{esc(d_name)}</span><span>{cnt} Doctor(s)</span></div>
            <div class="bar-track"><div class="bar-fill" style="width:{pct}%"></div></div>
        </div>
        """

    total_appt_for_bar = sum(r[1] for r in appt_stats) or 1
    appt_bars = ""
    for st_name, cnt in appt_stats:
        pct = int((cnt / total_appt_for_bar) * 100)
        color_cls = "green" if st_name == "Completed" else ("red" if st_name == "Cancelled" else "amber")
        appt_bars += f"""
        <div class="bar-row">
            <div class="bar-head"><span>{status_badge(st_name)}</span><span>{cnt} ({pct}%)</span></div>
            <div class="bar-track"><div class="bar-fill {color_cls}" style="width:{pct}%"></div></div>
        </div>
        """

    recent_rows = ""
    for aid, pid, pname, dname, adate, st in recent_appts:
        p_link = f'<a class="act-link act-edit" href="/patient/{pid}">{esc(pname)}</a>' if pid else esc(pname)
        recent_rows += f"""
        <tr>
            <td>#{aid}</td>
            <td>{p_link}</td>
            <td>{esc(dname)}</td>
            <td>{esc(adate)}</td>
            <td>{status_badge(st)}</td>
        </tr>
        """

    content = f"""
    <div class="topbar" style="border:none; margin-bottom:6px; padding-bottom:0;">
        <div>
            <h1>Executive Overview</h1>
            <div class="muted">Real-time summary across patients, doctors, appointments & billing</div>
        </div>
        <div class="no-print">
            <a class="btn btn-success" href="/add/bills">+ Create Bill Slip</a>
            <a class="btn" href="/add/patients">+ Register Patient</a>
            <button class="btn-outline" onclick="window.print()">Print Report</button>
        </div>
    </div>

    <div class="kpis">
        <div class="kpi sky">
            <div class="label">Total Patients</div>
            <div class="val">{pat_cnt}</div>
            <div class="sub"><a class="act-link act-edit" href="/table/patients">View records →</a></div>
        </div>
        <div class="kpi">
            <div class="label">Active Doctors</div>
            <div class="val">{doc_cnt}</div>
            <div class="sub">Across {dept_cnt} departments</div>
        </div>
        <div class="kpi">
            <div class="label">Appointments</div>
            <div class="val">{appt_cnt}</div>
            <div class="sub"><a class="act-link act-edit" href="/table/appointments">Manage schedule →</a></div>
        </div>
        <div class="kpi green">
            <div class="label">Collected Revenue</div>
            <div class="val">₹{paid_sum:,.2f}</div>
            <div class="sub">Paid bills total</div>
        </div>
        <div class="kpi amber">
            <div class="label">Pending Dues</div>
            <div class="val">₹{pending_sum:,.2f}</div>
            <div class="sub"><a class="act-link act-edit" href="/table/bills?filter=Pending">View pending →</a></div>
        </div>
    </div>

    <div class="grid-2">
        <div class="panel">
            <h3>Doctors by Department</h3>
            {dept_bars or '<div class="muted">No department data</div>'}
        </div>
        <div class="panel">
            <h3>Appointment Status Breakdown</h3>
            {appt_bars or '<div class="muted">No appointment data</div>'}
        </div>
    </div>

    <div class="panel">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <h3>Recent Appointments</h3>
            <a class="act-link act-edit" href="/table/appointments">All Appointments →</a>
        </div>
        <div class="table-wrap">
            <table>
                <thead>
                    <tr><th>ID</th><th>Patient</th><th>Doctor</th><th>Date</th><th>Status</th></tr>
                </thead>
                <tbody>{recent_rows or '<tr><td colspan="5" class="center">No appointments yet</td></tr>'}</tbody>
            </table>
        </div>
    </div>
    """
    return render_shell(content, active="dashboard", notice_msg=notice)


def build_query(table, q, filter_val, min_amt="", max_amt=""):
    params = []
    conditions = []

    if table == "doctors":
        sql = """
            SELECT d.doctor_id, d.doctor_name, d.specialization, d.consultation_fee, d.phone,
                   COALESCE(dp.dept_name, 'Unassigned') AS dept_name, dp.floor_no
            FROM doctors d
            LEFT JOIN departments dp ON d.dept_id = dp.dept_id
        """
        headers = ["ID", "Doctor Name", "Specialization", "Fee (₹)", "Phone", "Department", "Floor"]
        search_cols = ["d.doctor_name", "d.specialization", "d.phone", "dp.dept_name", "CAST(d.consultation_fee AS CHAR)"]
        if filter_val:
            conditions.append("d.dept_id = %s")
            params.append(filter_val)

    elif table == "appointments":
        sql = """
            SELECT a.appointment_id, a.patient_id, p.patient_name,
                   d.doctor_name, d.specialization, a.appointment_date, a.status
            FROM appointments a
            LEFT JOIN patients p ON a.patient_id = p.patient_id
            LEFT JOIN doctors d ON a.doctor_id = d.doctor_id
        """
        headers = ["ID", "Patient", "Doctor", "Specialization", "Date", "Status"]
        search_cols = ["p.patient_name", "d.doctor_name", "d.specialization", "a.status", "CAST(a.appointment_date AS CHAR)"]
        if filter_val:
            conditions.append("a.status = %s")
            params.append(filter_val)

    elif table == "bills":
        sql = """
            SELECT b.bill_id, b.receipt_no, b.patient_id, p.patient_name,
                   d.doctor_name, b.service_notes, b.amount, b.payment_status, b.bill_date
            FROM bills b
            LEFT JOIN patients p ON b.patient_id = p.patient_id
            LEFT JOIN doctors d ON b.doctor_id = d.doctor_id
        """
        headers = ["ID", "Receipt No", "Patient", "Doctor", "Notes", "Amount (₹)", "Status", "Date"]
        search_cols = [
            "b.receipt_no", "p.patient_name", "d.doctor_name", "b.service_notes",
            "b.payment_status", "CAST(b.amount AS CHAR)", "CAST(b.bill_date AS CHAR)"
        ]
        if filter_val:
            conditions.append("b.payment_status = %s")
            params.append(filter_val)
        if min_amt:
            try:
                conditions.append("b.amount >= %s")
                params.append(float(min_amt))
            except ValueError:
                pass
        if max_amt:
            try:
                conditions.append("b.amount <= %s")
                params.append(float(max_amt))
            except ValueError:
                pass

    elif table == "patients":
        sql = "SELECT patient_id, patient_name, age, gender, phone, city FROM patients"
        headers = ["ID", "Patient Name", "Age", "Gender", "Phone", "City"]
        search_cols = ["patient_name", "gender", "phone", "city", "CAST(age AS CHAR)"]
        if filter_val:
            conditions.append("gender = %s")
            params.append(filter_val)

    else:  # departments
        sql = "SELECT dept_id, dept_name, floor_no FROM departments"
        headers = ["ID", "Department Name", "Floor No"]
        search_cols = ["dept_name", "CAST(floor_no AS CHAR)"]
        if filter_val:
            conditions.append("floor_no = %s")
            params.append(filter_val)

    if q:
        pat = f"%{q}%"
        conditions.append("(" + " OR ".join(f"{c} LIKE %s" for c in search_cols) + ")")
        params.extend([pat] * len(search_cols))

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += f" ORDER BY {IDS[table]} DESC"
    return sql, params, headers


def build_filter_select(table, filter_val, cur):
    if table == "doctors":
        cur.execute("SELECT dept_id, dept_name FROM departments ORDER BY dept_name")
        opts = '<option value="">All Departments</option>'
        for did, dname in cur.fetchall():
            sel = "selected" if str(did) == str(filter_val) else ""
            opts += f'<option value="{did}" {sel}>{esc(dname)}</option>'
        return f'<select name="filter">{opts}</select>'

    if table == "appointments":
        opts = '<option value="">All Statuses</option>'
        for st in ["Scheduled", "Completed", "Cancelled"]:
            sel = "selected" if st == filter_val else ""
            opts += f'<option value="{st}" {sel}>{st}</option>'
        return f'<select name="filter">{opts}</select>'

    if table == "bills":
        opts = '<option value="">All Payment Statuses</option>'
        for ps in ["Pending", "Paid", "Cancelled"]:
            sel = "selected" if ps == filter_val else ""
            opts += f'<option value="{ps}" {sel}>{ps}</option>'
        return f'<select name="filter">{opts}</select>'

    if table == "patients":
        opts = '<option value="">All Genders</option>'
        for g in ["Male", "Female", "Other"]:
            sel = "selected" if g == filter_val else ""
            opts += f'<option value="{g}" {sel}>{g}</option>'
        return f'<select name="filter">{opts}</select>'

    if table == "departments":
        cur.execute("SELECT DISTINCT floor_no FROM departments ORDER BY floor_no")
        opts = '<option value="">All Floors</option>'
        for (fl,) in cur.fetchall():
            sel = "selected" if str(fl) == str(filter_val) else ""
            opts += f'<option value="{fl}" {sel}>Floor {fl}</option>'
        return f'<select name="filter">{opts}</select>'

    return ""


def format_row_cells(table, row):
    if table == "patients":
        pid, pname, age, gender, phone, city = row
        return [
            f"#{pid}",
            f'<a class="act-link act-edit" href="/patient/{pid}">{esc(pname)}</a>',
            esc(age),
            esc(gender),
            esc(phone),
            esc(city),
        ]
    if table == "doctors":
        did, dname, spec, fee, phone, dept_name, floor_no = row
        floor_txt = f"Floor {floor_no}" if floor_no is not None else "-"
        return [
            f"#{did}",
            esc(dname),
            esc(spec),
            f"₹{float(fee or 0):,.2f}",
            esc(phone),
            esc(dept_name),
            esc(floor_txt),
        ]

    if table == "appointments":
        aid, pid, pname, dname, spec, adate, st = row
        p_cell = f'<a class="act-link act-edit" href="/patient/{pid}">{esc(pname)}</a>' if pid else esc(pname)
        return [f"#{aid}", p_cell, esc(dname), esc(spec), esc(adate), status_badge(st)]

    if table == "bills":
        bid, rno, pid, pname, dname, notes, amt, pstatus, bdate = row
        p_cell = f'<a class="act-link act-edit" href="/patient/{pid}">{esc(pname)}</a>' if pid else esc(pname)
        r_disp = esc(rno) if rno else f"RCP-{bid:04d}"
        return [
            f"#{bid}",
            f'<b>{r_disp}</b>',
            p_cell,
            esc(dname or "-"),
            esc(notes or "-"),
            f"<b>₹{float(amt or 0):,.2f}</b>",
            status_badge(pstatus),
            esc(bdate),
        ]

    # departments
    did, dname, floor_no = row
    return [f"#{did}", esc(dname), f"Floor {esc(floor_no)}"]


def format_action_links(table, row):
    rec_id = row[0]
    links = [
        f'<a class="act-link act-edit" href="/edit/{table}/{rec_id}">Edit</a>',
    ]
    if table == "patients":
        links.insert(0, f'<a class="act-link act-ok" href="/patient/{rec_id}">Profile</a>')
    elif table == "appointments":
        st = row[6]
        if st != "Completed":
            links.append(f'<a class="act-link act-ok" href="/quick/appointment/{rec_id}/Completed">Complete</a>')
        if st != "Cancelled":
            links.append(f'<a class="act-link act-del" href="/quick/appointment/{rec_id}/Cancelled">Cancel</a>')
    elif table == "bills":
        pstatus = row[7]
        links.insert(0, f'<a class="act-link act-ok" href="/receipt/{rec_id}">Receipt</a>')
        links.append(f'<a class="act-link act-edit" href="/receipt/{rec_id}/download">Slip</a>')
        if pstatus != "Paid":
            links.append(f'<a class="act-link act-ok" href="/quick/bill/{rec_id}/Paid">Mark Paid</a>')

    links.append(
        f'<a class="act-link act-del" href="/delete/{table}/{rec_id}" '
        f'onclick="return confirm(\'Delete record #{rec_id}?\')">Delete</a>'
    )
    return "".join(links)


@app.route("/table/<table>")
def view(table):
    if not session.get("admin"):
        return redirect("/")
    if table not in TABLES:
        return render_shell("<h2>Invalid table</h2>", error_msg="Unknown table name.")

    q = request.args.get("q", "").strip()
    filter_val = request.args.get("filter", "").strip()
    min_amt = request.args.get("min_amt", "").strip()
    max_amt = request.args.get("max_amt", "").strip()
    notice = session.pop("notice", None)

    con = db()
    cur = con.cursor()
    filter_html = build_filter_select(table, filter_val, cur)
    sql, params, headers = build_query(table, q, filter_val, min_amt, max_amt)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    con.close()

    amount_inputs = ""
    if table == "bills":
        amount_inputs = f"""
        <input type="number" step="0.01" name="min_amt" value="{esc(min_amt)}" placeholder="Min ₹" style="width:95px;">
        <input type="number" step="0.01" name="max_amt" value="{esc(max_amt)}" placeholder="Max ₹" style="width:95px;">
        """

    export_qs = request.query_string.decode("utf-8")
    export_url = f"/export/{table}" + (f"?{export_qs}" if export_qs else "")

    th_html = "".join(f"<th>{esc(h)}</th>" for h in headers) + '<th class="actions-col">Actions</th>'
    body_rows = ""
    for row in rows:
        cells = "".join(f"<td>{c}</td>" for c in format_row_cells(table, row))
        body_rows += f"<tr>{cells}<td class='actions-col'>{format_action_links(table, row)}</td></tr>"

    if not body_rows:
        body_rows = f'<tr><td colspan="{len(headers) + 1}" class="center muted">No matching records found.</td></tr>'

    singular = table[:-1].title()
    content = f"""
    <div class="topbar" style="border:none; margin-bottom:6px; padding-bottom:0;">
        <div>
            <h1>{esc(table.title())} Management</h1>
            <div class="muted">Showing <b>{len(rows)}</b> record(s)</div>
        </div>
        <div class="no-print">
            <a class="btn btn-success" href="/add/{esc(table)}">+ Add {esc(singular)}</a>
            <a class="btn btn-outline" href="{esc(export_url)}">Export CSV</a>
            <button class="btn-outline" onclick="window.print()">Print</button>
        </div>
    </div>

    <form method="get" class="toolbar">
        <div class="toolbar-left">
            <input type="text" name="q" value="{esc(q)}" placeholder="Search {esc(table)}...">
            {filter_html}
            {amount_inputs}
            <button type="submit">Apply</button>
            <a class="btn btn-outline" href="/table/{esc(table)}">Reset</a>
        </div>
    </form>

    <div class="table-wrap">
        <table>
            <thead><tr>{th_html}</tr></thead>
            <tbody>{body_rows}</tbody>
        </table>
    </div>
    """
    return render_shell(content, active=table, notice_msg=notice)


def fetch_bill_receipt_data(bill_id):
    con = db()
    cur = con.cursor()
    cur.execute("""
        SELECT b.bill_id, b.receipt_no, b.patient_id, p.patient_name, p.age, p.gender,
               p.phone, p.city, b.doctor_id, d.doctor_name, d.specialization,
               dp.dept_name, b.service_notes, b.amount, b.payment_status, b.bill_date
        FROM bills b
        LEFT JOIN patients p ON b.patient_id = p.patient_id
        LEFT JOIN doctors d ON b.doctor_id = d.doctor_id
        LEFT JOIN departments dp ON d.dept_id = dp.dept_id
        WHERE b.bill_id = %s
    """, (bill_id,))
    row = cur.fetchone()
    cur.close()
    con.close()
    if not row:
        return None
    (
        bid, rno, pid, pname, age, gender, pphone, city,
        did, dname, spec, dept_name, notes, amt, pstatus, bdate
    ) = row
    return {
        "bill_id": bid,
        "receipt_no": rno or f"RCP-{bid:04d}",
        "patient_id": pid,
        "patient_name": pname or "N/A",
        "age": age if age is not None else "-",
        "gender": gender or "-",
        "phone": pphone or "-",
        "city": city or "-",
        "doctor_id": did,
        "doctor_name": dname or "General Duty Doctor",
        "specialization": spec or "Consultation",
        "dept_name": dept_name or "General",
        "notes": notes or "Hospital Medical Services",
        "amount": float(amt or 0),
        "payment_status": pstatus or "Pending",
        "bill_date": str(bdate),
    }


def build_receipt_html(data, standalone=False):
    badge_cls = "b-paid" if data["payment_status"] == "Paid" else ("b-cancelled" if data["payment_status"] == "Cancelled" else "b-pending")
    box_html = f"""
    <div class="receipt-box">
        <div class="receipt-head">
            <div>
                <h2 style="margin:0;">🏥 MediCare Multi-Specialty Hospital</h2>
                <div class="muted">Official Consultation & Billing Receipt • Generated {esc(datetime.now().strftime('%Y-%m-%d %H:%M'))}</div>
            </div>
            <div style="text-align:right;">
                <div><b>Receipt No:</b> {esc(data['receipt_no'])}</div>
                <div><b>Bill ID:</b> #{data['bill_id']}</div>
                <div><b>Date:</b> {esc(data['bill_date'])}</div>
                <div style="margin-top:6px;"><span class="badge {badge_cls}">{esc(data['payment_status'].upper())}</span></div>
            </div>
        </div>

        <div class="receipt-meta">
            <div>
                <div class="muted"><b>PATIENT DETAILS</b></div>
                <div><b>Name:</b> {esc(data['patient_name'])} (#{esc(data['patient_id'])})</div>
                <div><b>Age / Gender:</b> {esc(data['age'])} yrs • {esc(data['gender'])}</div>
                <div><b>Phone / City:</b> {esc(data['phone'])} • {esc(data['city'])}</div>
            </div>
            <div>
                <div class="muted"><b>CONSULTING DOCTOR</b></div>
                <div><b>Doctor:</b> {esc(data['doctor_name'])}</div>
                <div><b>Specialization:</b> {esc(data['specialization'])}</div>
                <div><b>Department:</b> {esc(data['dept_name'])}</div>
            </div>
        </div>

        <table>
            <thead>
                <tr><th>Description / Service Notes</th><th style="text-align:right;">Amount (₹)</th></tr>
            </thead>
            <tbody>
                <tr>
                    <td>{esc(data['notes'])}</td>
                    <td style="text-align:right;"><b>₹{data['amount']:,.2f}</b></td>
                </tr>
            </tbody>
        </table>

        <div class="receipt-total">
            Total Amount: ₹{data['amount']:,.2f}
        </div>
        <p class="muted center" style="margin-top:16px; margin-bottom:0;">
            Thank you for choosing MediCare Hospital. Wishing you a speedy recovery!
        </p>
    </div>
    """
    if standalone:
        return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Receipt {esc(data['receipt_no'])}</title>
{STYLE}
</head>
<body>
<div class="container">
{box_html}
</div>
</body>
</html>"""
    return box_html


@app.route("/receipt/<int:bill_id>")
def view_receipt(bill_id):
    if not session.get("admin"):
        return redirect("/")
    data = fetch_bill_receipt_data(bill_id)
    if not data:
        return render_shell("<h2>Receipt not found</h2>", active="bills", error_msg="Invalid bill ID.")

    notice = session.pop("notice", None)
    paid_btn = ""
    if data["payment_status"] != "Paid":
        paid_btn = f'<a class="btn btn-success" href="/quick/bill/{bill_id}/Paid">Mark as Paid</a>'

    content = f"""
    <div class="topbar no-print" style="border:none; margin-bottom:6px; padding-bottom:0;">
        <div>
            <h1>Bill Slip & Receipt</h1>
            <div class="muted">Preview, print, or download official receipt</div>
        </div>
        <div>
            {paid_btn}
            <a class="btn" href="/receipt/{bill_id}/download">Download Bill Slip (.html)</a>
            <a class="btn btn-outline" href="/receipt/{bill_id}/txt">Download (.txt)</a>
            <button class="btn-outline" onclick="window.print()">Print / Save PDF</button>
            <a class="btn btn-outline" href="/table/bills">← Bills</a>
        </div>
    </div>
    {build_receipt_html(data, standalone=False)}
    """
    return render_shell(content, active="bills", notice_msg=notice)


@app.route("/receipt/<int:bill_id>/download")
def download_receipt_html(bill_id):
    if not session.get("admin"):
        return redirect("/")
    data = fetch_bill_receipt_data(bill_id)
    if not data:
        return "Receipt not found", 404
    html_doc = build_receipt_html(data, standalone=True)
    fname = f"{data['receipt_no'].replace(' ', '_')}_slip.html"
    return Response(
        html_doc,
        mimetype="text/html",
        headers={"Content-Disposition": f"attachment; filename={fname}"},
    )


@app.route("/receipt/<int:bill_id>/txt")
def download_receipt_txt(bill_id):
    if not session.get("admin"):
        return redirect("/")
    data = fetch_bill_receipt_data(bill_id)
    if not data:
        return "Receipt not found", 404
    txt = (
        "==================================================\n"
        "       MEDICARE MULTI-SPECIALTY HOSPITAL\n"
        "            OFFICIAL BILL RECEIPT\n"
        "==================================================\n"
        f"Receipt No : {data['receipt_no']} (Bill #{data['bill_id']})\n"
        f"Bill Date  : {data['bill_date']}\n"
        f"Status     : {data['payment_status']}\n"
        "--------------------------------------------------\n"
        f"Patient    : {data['patient_name']} (ID: {data['patient_id']})\n"
        f"Age/Gender : {data['age']} / {data['gender']}\n"
        f"Phone/City : {data['phone']} / {data['city']}\n"
        "--------------------------------------------------\n"
        f"Doctor     : {data['doctor_name']}\n"
        f"Specialty  : {data['specialization']} ({data['dept_name']})\n"
        f"Details    : {data['notes']}\n"
        "--------------------------------------------------\n"
        f"TOTAL DUE  : Rs. {data['amount']:,.2f}\n"
        "==================================================\n"
    )
    fname = f"{data['receipt_no'].replace(' ', '_')}_receipt.txt"
    return Response(
        txt,
        mimetype="text/plain",
        headers={"Content-Disposition": f"attachment; filename={fname}"},
    )


@app.route("/patient/<int:patient_id>")
def patient_profile(patient_id):
    if not session.get("admin"):
        return redirect("/")

    con = db()
    cur = con.cursor()

    cur.execute("SELECT * FROM patients WHERE patient_id = %s", (patient_id,))
    pat = cur.fetchone()
    if not pat:
        cur.close()
        con.close()
        return render_shell("<h2>Patient not found</h2>", active="patients", error_msg="Invalid patient ID.")

    _, pname, age, gender, phone, city = pat

    cur.execute("""
        SELECT a.appointment_id, d.doctor_name, d.specialization, dp.dept_name, a.appointment_date, a.status
        FROM appointments a
        LEFT JOIN doctors d ON a.doctor_id = d.doctor_id
        LEFT JOIN departments dp ON d.dept_id = dp.dept_id
        WHERE a.patient_id = %s
        ORDER BY a.appointment_date DESC
    """, (patient_id,))
    appts = cur.fetchall()

    cur.execute("""
        SELECT b.bill_id, b.receipt_no, d.doctor_name, b.amount, b.payment_status, b.bill_date
        FROM bills b
        LEFT JOIN doctors d ON b.doctor_id = d.doctor_id
        WHERE b.patient_id = %s
        ORDER BY b.bill_date DESC
    """, (patient_id,))
    bills_list = cur.fetchall()

    cur.close()
    con.close()

    total_billed = sum(float(b[3] or 0) for b in bills_list if b[4] != "Cancelled")
    total_paid = sum(float(b[3] or 0) for b in bills_list if b[4] == "Paid")
    total_due = sum(float(b[3] or 0) for b in bills_list if b[4] == "Pending")

    appt_rows = "".join(
        f"<tr><td>#{a[0]}</td><td>{esc(a[1])}</td><td>{esc(a[2])}</td><td>{esc(a[3])}</td><td>{esc(a[4])}</td><td>{status_badge(a[5])}</td></tr>"
        for a in appts
    ) or '<tr><td colspan="6" class="center muted">No appointments for this patient</td></tr>'

    bill_rows = "".join(
        f"<tr><td><a class='act-link act-edit' href='/receipt/{b[0]}'>{esc(b[1] or f'RCP-{b[0]:04d}')}</a></td>"
        f"<td>{esc(b[2] or '-')}</td><td><b>₹{float(b[3] or 0):,.2f}</b></td><td>{status_badge(b[4])}</td><td>{esc(b[5])}</td></tr>"
        for b in bills_list
    ) or '<tr><td colspan="5" class="center muted">No bills for this patient</td></tr>'

    content = f"""
    <div class="topbar" style="border:none; margin-bottom:6px; padding-bottom:0;">
        <div>
            <h1>Patient Case Sheet: {esc(pname)} <span class="muted">(#{patient_id})</span></h1>
            <div class="muted">{esc(gender)} • {esc(age)} yrs • {esc(city)} • 📞 {esc(phone)}</div>
        </div>
        <div class="no-print">
            <a class="btn btn-outline" href="/edit/patients/{patient_id}">Edit Patient</a>
            <button class="btn-outline" onclick="window.print()">Print Case Sheet</button>
            <a class="btn" href="/table/patients">← Back to Patients</a>
        </div>
    </div>

    <div class="kpis">
        <div class="kpi"><div class="label">Appointments</div><div class="val">{len(appts)}</div></div>
        <div class="kpi sky"><div class="label">Total Billed</div><div class="val">₹{total_billed:,.2f}</div></div>
        <div class="kpi green"><div class="label">Total Paid</div><div class="val">₹{total_paid:,.2f}</div></div>
        <div class="kpi amber"><div class="label">Pending Balance</div><div class="val">₹{total_due:,.2f}</div></div>
    </div>

    <div class="grid-2">
        <div class="panel">
            <h3>Appointment History</h3>
            <div class="table-wrap">
                <table>
                    <thead><tr><th>ID</th><th>Doctor</th><th>Spec</th><th>Dept</th><th>Date</th><th>Status</th></tr></thead>
                    <tbody>{appt_rows}</tbody>
                </table>
            </div>
        </div>
        <div class="panel">
            <h3>Billing & Receipts</h3>
            <div class="table-wrap">
                <table>
                    <thead><tr><th>Receipt</th><th>Doctor</th><th>Amount</th><th>Status</th><th>Date</th></tr></thead>
                    <tbody>{bill_rows}</tbody>
                </table>
            </div>
        </div>
    </div>
    """
    return render_shell(content, active="patients")


@app.route("/quick/appointment/<int:appt_id>/<new_status>")
def quick_appt_status(appt_id, new_status):
    if not session.get("admin"):
        return redirect("/")
    if new_status not in ("Scheduled", "Completed", "Cancelled"):
        return redirect("/table/appointments")

    con = db()
    cur = con.cursor()
    cur.execute("UPDATE appointments SET status = %s WHERE appointment_id = %s", (new_status, appt_id))
    con.commit()
    cur.close()
    con.close()
    session["notice"] = f"Appointment #{appt_id} marked as {new_status}."
    return redirect("/table/appointments")


@app.route("/quick/bill/<int:bill_id>/<new_status>")
def quick_bill_status(bill_id, new_status):
    if not session.get("admin"):
        return redirect("/")
    if new_status not in ("Pending", "Paid", "Cancelled"):
        return redirect("/table/bills")

    con = db()
    cur = con.cursor()
    cur.execute("UPDATE bills SET payment_status = %s WHERE bill_id = %s", (new_status, bill_id))
    con.commit()
    cur.close()
    con.close()
    session["notice"] = f"Bill #{bill_id} marked as {new_status}."
    return redirect(f"/receipt/{bill_id}")


@app.route("/export/<table>")
def export_csv(table):
    if not session.get("admin"):
        return redirect("/")
    if table not in TABLES:
        return "Invalid table", 400

    q = request.args.get("q", "").strip()
    filter_val = request.args.get("filter", "").strip()
    min_amt = request.args.get("min_amt", "").strip()
    max_amt = request.args.get("max_amt", "").strip()

    con = db()
    cur = con.cursor()
    sql, params, headers = build_query(table, q, filter_val, min_amt, max_amt)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    con.close()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    for r in rows:
        if table == "appointments":
            writer.writerow([r[0], r[2], r[3], r[4], r[5], r[6]])
        elif table == "bills":
            writer.writerow([r[0], r[1], r[3], r[4], r[5], r[6], r[7], r[8]])
        else:
            writer.writerow(list(r))

    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={table}_report.csv"},
    )


@app.route("/add/<table>", methods=["GET", "POST"])
def add(table):
    if not session.get("admin"):
        return redirect("/")
    if table not in TABLES:
        return render_shell("<h2>Invalid table</h2>", error_msg="Unknown table name.")

    fields = TABLES[table]
    con = db()
    cur = con.cursor()
    fk_options = get_fk_options(cur)
    error_msg = None

    if request.method == "POST":
        values = []
        for f in fields:
            val = request.form.get(f, "").strip()
            if table == "bills" and f == "receipt_no" and not val:
                cur.execute("SELECT COALESCE(MAX(bill_id), 0) + 1 FROM bills")
                next_id = cur.fetchone()[0]
                val = f"RCP-{1000 + next_id}"
            values.append(val)

        try:
            placeholders = ",".join(["%s"] * len(fields))
            sql = f"INSERT INTO {table} ({','.join(fields)}) VALUES ({placeholders})"
            cur.execute(sql, values)
            new_id = cur.lastrowid
            con.commit()
            cur.close()
            con.close()
            session["notice"] = f"New {table[:-1]} record added successfully!"
            if table == "bills" and new_id:
                return redirect(f"/receipt/{new_id}")
            return redirect(f"/table/{table}")
        except mysql.connector.Error as err:
            con.rollback()
            error_msg = f"Could not save record: {err.msg}"

    cur.close()
    con.close()

    inputs_html = "".join(render_field_input(f, "", fk_options, is_add=True) for f in fields)
    form_html = f"""
    <div class="form-card">
        <h2 class="center">Add {esc(table[:-1].title())}</h2>
        <form method="post">
            {inputs_html}
            <div class="center" style="margin-top:14px;">
                <button type="submit" class="btn-success">Save Record</button>
                <a class="btn btn-outline" href="/table/{esc(table)}">Cancel</a>
            </div>
        </form>
    </div>
    """
    return render_shell(form_html, active=table, error_msg=error_msg)


@app.route("/edit/<table>/<int:record_id>", methods=["GET", "POST"])
def edit(table, record_id):
    if not session.get("admin"):
        return redirect("/")
    if table not in TABLES:
        return render_shell("<h2>Invalid table</h2>", error_msg="Unknown table name.")

    fields = TABLES[table]
    con = db()
    cur = con.cursor()
    fk_options = get_fk_options(cur)
    error_msg = None

    if request.method == "POST":
        values = [request.form.get(f, "").strip() for f in fields]
        try:
            set_clause = ", ".join(f"{f}=%s" for f in fields)
            sql = f"UPDATE {table} SET {set_clause} WHERE {IDS[table]}=%s"
            cur.execute(sql, values + [record_id])
            con.commit()
            cur.close()
            con.close()
            session["notice"] = f"Record #{record_id} updated successfully!"
            return redirect(f"/table/{table}")
        except mysql.connector.Error as err:
            con.rollback()
            error_msg = f"Could not update record: {err.msg}"

    cur.execute(f"SELECT * FROM {table} WHERE {IDS[table]}=%s", (record_id,))
    row = cur.fetchone()
    desc_cols = [d[0] for d in cur.description] if cur.description else []
    cur.close()
    con.close()

    if row is None:
        return render_shell("<h2>Record not found</h2>", active=table, error_msg="Record does not exist.")

    row_map = dict(zip(desc_cols, row))
    inputs_html = "".join(
        render_field_input(field, row_map.get(field, ""), fk_options, is_add=False)
        for field in fields
    )
    form_html = f"""
    <div class="form-card">
        <h2 class="center">Edit {esc(table[:-1].title())} #{record_id}</h2>
        <form method="post">
            {inputs_html}
            <div class="center" style="margin-top:14px;">
                <button type="submit">Update Record</button>
                <a class="btn btn-outline" href="/table/{esc(table)}">Cancel</a>
            </div>
        </form>
    </div>
    """
    return render_shell(form_html, active=table, error_msg=error_msg)


@app.route("/delete/<table>/<int:record_id>")
def delete(table, record_id):
    if not session.get("admin"):
        return redirect("/")
    if table not in TABLES:
        return render_shell("<h2>Invalid table</h2>", error_msg="Unknown table name.")

    con = db()
    cur = con.cursor()
    try:
        cur.execute(f"DELETE FROM {table} WHERE {IDS[table]}=%s", (record_id,))
        con.commit()
        cur.close()
        con.close()
        session["notice"] = f"Record #{record_id} deleted."
        return redirect(f"/table/{table}")
    except mysql.connector.Error as err:
        con.rollback()
        cur.close()
        con.close()
        return render_shell(
            f'<div class="center"><a class="btn" href="/table/{esc(table)}">← Back to {esc(table.title())}</a></div>',
            active=table,
            error_msg=f"Cannot delete record #{record_id} because other records reference it (Foreign Key constraint): {err.msg}",
        )


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)