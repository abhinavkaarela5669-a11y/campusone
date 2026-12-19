"""CampusOne: one app for campus life.

DTET group project (Group 8), IIM Bodh Gaya, Term V.
A Streamlit prototype with a project showcase, a live multi-role app
(Student, Professor, PGP Office), architecture diagrams, KPIs/ROI and governance.
Black glass and White themes. All people, classes, menus and companies in the live app are simulated (fictional) data.
"""
import sqlite3
import datetime as dt
from zoneinfo import ZoneInfo

import streamlit as st

st.set_page_config(page_title="CampusOne", page_icon=":material/school:", layout="wide")

IST = ZoneInfo("Asia/Kolkata")
def now(): return dt.datetime.now(IST)
def today(): return now().date()
def ts(): return now().isoformat(timespec="seconds")

# ----------------------------------------------------------------- sample reference data
TEAM = [("Saurav Kumar", "MBA/4059/11"), ("Adhithya K A", "MBA/2005/11"), ("Krishnan M U", "MBA/4037/11"),
        ("Musunuru Varsha", "MBA/1044/11"), ("Abhinav Karela", "MBA/3001/11"), ("Kushal Ghosh", "MBA/4039/11"),
        ("Sougata Hemram", "MBA/2078/11"), ("Abhinav Verma", "MBA/3002/11"), ("Chetan Kumar Kawadeti", "MBA/2024/11"),
        ("Akash Kumar", "MBA/3005/11")]

# ---- simulated student body (fictional names, generated deterministically) ----
import random as _r
_FIRST = ["Aarav", "Diya", "Kabir", "Ananya", "Rohan", "Ishita", "Arjun", "Meera", "Vivaan", "Saanvi", "Aditya", "Kavya",
          "Rahul", "Priya", "Siddharth", "Neha", "Karan", "Pooja", "Nikhil", "Sneha", "Varun", "Riya", "Manish", "Aditi",
          "Harsh", "Tanvi", "Yash", "Shreya", "Abhishek", "Nandini", "Gaurav", "Simran", "Akash", "Isha", "Pranav", "Divya"]
_LAST = ["Mehta", "Nair", "Singh", "Sharma", "Iyer", "Reddy", "Gupta", "Das", "Patel", "Kumar", "Joshi", "Menon", "Rao",
         "Banerjee", "Chauhan", "Mishra", "Pillai", "Verma", "Kulkarni", "Bose", "Yadav", "Saxena", "Agarwal", "Ghosh"]
_rng = _r.Random(11)
STUDENTS = {}
for _i in range(120):
    _name = f"{_FIRST[_i % len(_FIRST)]} {_rng.choice(_LAST)}"
    _sec = "ABCD"[_i % 4]
    STUDENTS[f"s{_i + 1}"] = dict(
        name=_name, prog=f"PGP 2025-27 · Sec {_sec}", roll=f"PGP/25/{_i + 1:03d}",
        dob=f"{_rng.randint(1, 28):02d} {_rng.choice(['Jan','Mar','May','Jul','Sep','Nov'])} {_rng.randint(1998, 2003)}",
        blood=_rng.choice(["A+", "B+", "O+", "AB+", "O-", "A-", "B-"]),
        phone=f"+91 9{_rng.randint(0, 9)}xxx {_rng.randint(10000, 99999)}",
        emergency=f"{_rng.choice(['Father', 'Mother', 'Sibling'])} · +91 9{_rng.randint(0, 9)}xxx {_rng.randint(10000, 99999)}",
        room=f"Hostel {_rng.choice('ABGH')} · {_rng.randint(1, 4)}{_rng.randint(0, 2)}{_rng.randint(1, 9)}")
PRIVATE = [("dob", "Date of birth"), ("blood", "Blood group"), ("phone", "Phone"),
           ("emergency", "Emergency contact"), ("room", "Hostel room")]
PROF = "Prof. R. Verma"
PROF_COURSES = ["Digital Transformation & ET", "Platform Strategy"]

TIMETABLE = {  # weekday: Monday=0
    0: [("09:00", "10:30", "Digital Transformation & ET", "CR-3", "Prof. R. Verma"),
        ("11:00", "12:30", "Financial Analytics", "CR-1", "Prof. N. Iyer"),
        ("14:30", "16:00", "Fixed Income Securities", "CR-2", "Prof. S. Rao")],
    1: [("09:00", "10:30", "Mergers & Acquisitions", "CR-4", "Prof. A. Khan"),
        ("11:00", "12:30", "Platform Strategy", "CR-3", "Prof. R. Verma")],
    2: [("09:00", "10:30", "Financial Analytics", "Computer Lab", "Prof. N. Iyer"),
        ("14:30", "16:00", "Digital Transformation & ET", "CR-3", "Prof. R. Verma")],
    3: [("11:00", "12:30", "Fixed Income Securities", "CR-2", "Prof. S. Rao"),
        ("14:30", "16:00", "Mergers & Acquisitions", "CR-4", "Prof. A. Khan")],
    4: [("09:00", "10:30", "Platform Strategy", "CR-3", "Prof. R. Verma"),
        ("11:00", "12:30", "Digital Transformation & ET", "Auditorium", "Prof. R. Verma")],
    5: [("10:00", "11:30", "Guest lecture: Industry perspective", "Auditorium", "Visiting faculty")],
    6: [],
}
MEALS = [("Breakfast", "07:30", "09:30"), ("Lunch", "12:30", "14:30"), ("Snacks", "17:00", "18:00"), ("Dinner", "20:00", "22:00")]
MENU = {
    0: ["Poha, jalebi, tea", "Rajma chawal, roti, curd", "Bread pakoda, tea", "Mix veg, dal tadka, roti, rice"],
    1: ["Aloo paratha, curd", "Kadhi pakoda, rice, roti", "Maggi, coffee", "Chicken curry / paneer, rice, roti"],
    2: ["Idli sambar, chutney", "Dal makhani, jeera rice, roti", "Vada pav, tea", "Litti chokha, salad, gulab jamun"],
    3: ["Upma, banana, tea", "Chole, rice, roti, salad", "Sandwich, coffee", "Egg curry / malai kofta, roti, rice"],
    4: ["Puri sabzi, tea", "Veg pulao, dal, roti", "Momos, tea", "Kadai paneer, roti, rice, halwa"],
    5: ["Dosa, sambar", "Special thali", "Pakoda, tea", "Fried rice, manchurian, ice cream"],
    6: ["Chole bhature, tea", "Veg biryani, raita, salad", "Samosa, coffee", "Paneer butter masala, roti, kheer"],
}
HOURS = list(range(7, 22))
STAGES = ["applied", "shortlisted", "interview", "offer", "rejected"]
STAGE_LABEL = {"applied": "Applied", "shortlisted": "Shortlisted", "interview": "Interview", "offer": "Offer", "rejected": "Not selected"}

# ----------------------------------------------------------------- database (shared by everyone using the app)
@st.cache_resource
def get_db():
    con = sqlite3.connect("campusone.db", check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.executescript("""
    CREATE TABLE IF NOT EXISTS assignments(id INTEGER PRIMARY KEY, course TEXT, title TEXT, due TEXT, descr TEXT, prof TEXT, posted TEXT);
    CREATE TABLE IF NOT EXISTS submissions(assignment_id INT, student TEXT, content TEXT, submitted TEXT, comment TEXT, PRIMARY KEY(assignment_id, student));
    CREATE TABLE IF NOT EXISTS leaves(id INTEGER PRIMARY KEY, student TEXT, from_d TEXT, to_d TEXT, type TEXT, reason TEXT, status TEXT, remark TEXT, applied TEXT, decided TEXT);
    CREATE TABLE IF NOT EXISTS laundry(day TEXT, hour INT, machine INT, student TEXT, booked TEXT, PRIMARY KEY(day, hour, machine));
    CREATE TABLE IF NOT EXISTS companies(id INTEGER PRIMARY KEY, name TEXT, role TEXT, ctc REAL, loc TEXT, elig TEXT, deadline TEXT, ppt TEXT, test TEXT, intv TEXT);
    CREATE TABLE IF NOT EXISTS applications(company_id INT, student TEXT, stage TEXT, applied TEXT, PRIMARY KEY(company_id, student));
    CREATE TABLE IF NOT EXISTS id_access_log(id INTEGER PRIMARY KEY, student TEXT, purpose TEXT, by_whom TEXT, at TEXT);
    """)
    if con.execute("SELECT COUNT(*) FROM assignments").fetchone()[0] == 0:
        seed(con)
    return con

def seed(con):
    """Simulated term: about 60 days of history plus the coming week. Deterministic (fixed random seed)."""
    rng = _r.Random(42)
    T0 = now().replace(minute=0, second=0, microsecond=0)
    d = lambda n: (today() + dt.timedelta(days=n)).isoformat()
    at = lambda days_ago, hour=None: (T0 - dt.timedelta(days=days_ago) + dt.timedelta(hours=(hour if hour is not None else rng.randint(8, 20)) - T0.hour)).isoformat(timespec="seconds")
    sids = list(STUDENTS)

    # assignments (10, mixed courses; some past, some upcoming)
    A = [("Digital Transformation & ET", "Platform strategy memo", 3, PROF), ("Platform Strategy", "Metcalfe numericals set", 6, PROF),
         ("Digital Transformation & ET", "Digital readiness index exercise", -20, PROF), ("Platform Strategy", "Ecosystem journey canvas", -9, PROF),
         ("Financial Analytics", "Credit risk scorecard", -15, "Prof. N. Iyer"), ("Financial Analytics", "Portfolio VaR case", 4, "Prof. N. Iyer"),
         ("Fixed Income Securities", "Bond duration problem set", -12, "Prof. S. Rao"), ("Fixed Income Securities", "Yield curve report", 8, "Prof. S. Rao"),
         ("Mergers & Acquisitions", "Deal valuation memo", -5, "Prof. A. Khan"), ("Mergers & Acquisitions", "Synergy case write-up", 10, "Prof. A. Khan")]
    for i, (course, title, due, prof) in enumerate(A, 1):
        con.execute("INSERT INTO assignments(id,course,title,due,descr,prof,posted) VALUES(?,?,?,?,?,?,?)",
                    (i, course, title, d(due), "Submit a link to your file with a short summary.", prof, at(max(due, 0) + 10 if due > 0 else -due + 10)))
        rate = rng.uniform(0.86, 0.96) if due < 0 else rng.uniform(0.25, 0.55)
        for sid in sids:
            if rng.random() < rate:
                lag = rng.randint(1, 6)
                when = at(max(-due + lag - 6, 0) if due < 0 else rng.randint(0, 3))
                comment = rng.choice(["Good structure, tighten the numbers.", "Well argued.", "Cite sources for the data.", "Clear and concise.", ""]) if due < 0 else ""
                con.execute("INSERT INTO submissions VALUES(?,?,?,?,?)", (i, sid, f"drive.example/{sid}-{i}", when, comment))

    # leave requests (about 260 over the term; a few pending)
    types = ["Medical"] * 4 + ["Family"] * 3 + ["Placement / internship"] * 3 + ["Personal"] * 2
    reasons = {"Medical": "Fever, doctor advised rest.", "Family": "Family function at home.",
               "Placement / internship": "Interview round in another city.", "Personal": "Personal work, documents attached."}
    for _ in range(260):
        sid = rng.choice(sids); ago = rng.randint(1, 60); typ = rng.choice(types)
        start = -ago + rng.randint(1, 4); length = rng.choice([0, 0, 1, 1, 2, 3])
        hours = min(rng.lognormvariate(1.3, 0.7), 40)
        applied = T0 - dt.timedelta(days=ago, hours=rng.randint(0, 10))
        decided = applied + dt.timedelta(hours=hours)
        status = "approved" if rng.random() < 0.9 else "rejected"
        con.execute("INSERT INTO leaves(student,from_d,to_d,type,reason,status,remark,applied,decided) VALUES(?,?,?,?,?,?,?,?,?)",
                    (sid, d(start), d(start + length), typ, reasons[typ], status,
                     "" if status == "approved" else "Clashes with an evaluation; please reschedule.",
                     applied.isoformat(timespec="seconds"), decided.isoformat(timespec="seconds")))
    for k in range(6):
        sid = rng.choice(sids); typ = rng.choice(types)
        con.execute("INSERT INTO leaves(student,from_d,to_d,type,reason,status,remark,applied) VALUES(?,?,?,?,?,'pending','',?)",
                    (sid, d(1 + k % 3), d(2 + k % 3), typ, reasons[typ], (T0 - dt.timedelta(hours=1 + 3 * k)).isoformat(timespec="seconds")))

    # laundry: last 30 days busy in the evenings, next 7 days partly booked
    weight = {h: (3 if h in (19, 20, 21) else 2 if h in (7, 8, 17, 18) else 1) for h in HOURS}
    for off in range(-30, 7):
        day = d(off)
        for h in HOURS:
            if off == 0 and h <= now().hour + 1:
                p = 0.0 if h > now().hour else 0.5 * weight[h] / 3 + 0.2
            else:
                p = (0.25 + 0.22 * weight[h]) * (0.55 if off > 0 else 1) * (1.15 if dt.date.fromisoformat(day).weekday() >= 5 else 1)
            for m in (1, 2):
                if rng.random() < min(p, 0.95):
                    con.execute("INSERT INTO laundry VALUES(?,?,?,?,?)", (day, h, m, rng.choice(sids), at(max(-off, 0) + 1)))

    # placements: 15 companies across the season
    comps = [("Northwind Consulting", "Business analyst", 16, "Gurugram"), ("Kosi Fintech", "Product manager", 18.5, "Bengaluru"),
             ("Bodhi Retail Analytics", "Category manager", 13, "Mumbai"), ("Ganga Capital", "Investment analyst", 17, "Mumbai"),
             ("Magadh Motors", "Sales manager", 12, "Pune"), ("Nalanda Health", "Operations manager", 11.5, "Hyderabad"),
             ("Vaishali Foods", "Brand manager", 14, "Kolkata"), ("Patliputra Bank", "Credit analyst", 15, "Mumbai"),
             ("Rajgir Logistics", "Supply chain analyst", 10.5, "Chennai"), ("Sone Energy", "Strategy associate", 16.5, "Delhi"),
             ("Mithila Media", "Marketing manager", 13.5, "Noida"), ("Koshi Cloud", "Product analyst", 19, "Bengaluru"),
             ("Bihar Agritech", "Business development", 10, "Patna"), ("Lumbini Insurance", "Risk analyst", 12.5, "Mumbai"),
             ("Ashoka Advisory", "Consultant", 22, "Gurugram")]
    elig = ["CGPA 6.5+, no active backlogs", "All PGP students", "Finance or analytics electives", "Marketing electives preferred"]
    for i, (name, role, ctc, loc) in enumerate(comps, 1):
        dl = -40 + i * 3 + rng.randint(-1, 1)
        con.execute("INSERT INTO companies(id,name,role,ctc,loc,elig,deadline,ppt,test,intv) VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (i, name, role, ctc, loc, rng.choice(elig), d(dl), d(dl + 1), d(dl + 2), d(dl + 4)))
        n_app = rng.randint(18, 45) if dl < 0 else rng.randint(4, 14)
        for sid in rng.sample(sids, n_app):
            if dl + 4 < 0:      # process finished
                r = rng.random(); stage = "offer" if r < 0.10 else "interview" if r < 0.16 else "rejected"
            elif dl < 0:        # mid-process
                r = rng.random(); stage = "interview" if r < 0.3 else "shortlisted" if r < 0.6 else "rejected"
            else:
                stage = "applied"
            con.execute("INSERT INTO applications VALUES(?,?,?,?)", (i, sid, stage, at(max(-dl, 0) + 2)))

    # ID access log
    purposes = ["Hostel or security check", "Medical emergency", "Exam hall verification", "Placement document check"]
    for _ in range(28):
        con.execute("INSERT INTO id_access_log(student,purpose,by_whom,at) VALUES(?,?,'PGP Office',?)",
                    (rng.choice(sids), rng.choice(purposes), at(rng.randint(1, 45))))
    con.commit()

db = get_db()
def q(sql, args=()): return [dict(r) for r in db.execute(sql, args).fetchall()]
def run(sql, args=()):
    db.execute(sql, args); db.commit()

# ----------------------------------------------------------------- helpers
def fmt(d): return dt.date.fromisoformat(d).strftime("%d %b")
def days_to(d): return (dt.date.fromisoformat(d) - today()).days
def due_text(d):
    n = days_to(d)
    return "Overdue" if n < 0 else "Due today" if n == 0 else "Due tomorrow" if n == 1 else f"Due {fmt(d)}"
def hm(s): h, m = map(int, s.split(":")); return h * 60 + m
def mins_now(): n = now(); return n.hour * 60 + n.minute
def placement_status(sid):
    stages = [a["stage"] for a in q("SELECT stage FROM applications WHERE student=?", (sid,))]
    if "offer" in stages: return "Placed"
    if {"shortlisted", "interview"} & set(stages): return "In process"
    return "Applied" if stages else "Not started"
def initials(name): return "".join(w[0] for w in name.split()[:2]).upper()


# ----------------------------------------------------------------- theme
if "theme" not in st.session_state:
    st.session_state.theme = "Black glass"
DARK = st.session_state.theme != "White"
V = dict(bg="#05060a", panel="rgba(255,255,255,0.045)", panel2="rgba(255,255,255,0.08)", line="rgba(255,255,255,0.10)",
         ink="#f3f5fa", mut="#9aa3b8", soft="rgba(255,255,255,0.06)", side="#0b0c12", input="#11131b") if DARK else \
    dict(bg="#f5f6fa", panel="#ffffff", panel2="#f0f2f8", line="#e2e6ef", ink="#0b1f4b", mut="#5a6b8c",
         soft="#eef1f7", side="#ffffff", input="#f3f5fa")
APP_URL = "https://campusone-group8.streamlit.app"
QR_SVG = "PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxOTgiIGhlaWdodD0iMTk4IiBjbGFzcz0ic2Vnbm8iPjxnIHRyYW5zZm9ybT0ic2NhbGUoNikiPjxwYXRoIGZpbGw9IiNmZmYiIGQ9Ik0wIDBoMzN2MzNoLTMzeiIvPjxwYXRoIGNsYXNzPSJxcmxpbmUiIHN0cm9rZT0iIzBiMWY0YiIgZD0iTTIgMi41aDdtMyAwaDFtNCAwaDFtMyAwaDFtMiAwaDdtLTI5IDFoMW01IDBoMW0xIDBoM20yIDBoMW0xIDBoM20xIDBoMm0xIDBoMW01IDBoMW0tMjkgMWgxbTEgMGgzbTEgMGgxbTQgMGgxbTIgMGgxbTEgMGgxbTEgMGgxbTMgMGgxbTEgMGgzbTEgMGgxbS0yOSAxaDFtMSAwaDNtMSAwaDFtMiAwaDFtMiAwaDFtMSAwaDJtMyAwaDJtMSAwaDFtMSAwaDNtMSAwaDFtLTI5IDFoMW0xIDBoM20xIDBoMW0xIDBoMW0xIDBoMW0xIDBoMW0yIDBoMW0xIDBoMW0xIDBoMW0yIDBoMW0xIDBoM20xIDBoMW0tMjkgMWgxbTUgMGgxbTIgMGg1bTEgMGgxbTEgMGgxbTEgMGgybTEgMGgxbTUgMGgxbS0yOSAxaDdtMSAwaDFtMSAwaDFtMSAwaDFtMSAwaDFtMSAwaDFtMSAwaDFtMSAwaDFtMSAwaDdtLTIwIDFoNW0yIDBoMm0yIDBoMW0tMjEgMWgxbTEgMGgxbTEgMGgxbTEgMGgxbTIgMGg0bTEgMGg3bTMgMGgxbTIgMGgxbS0yOCAxaDJtMSAwaDNtMSAwaDFtMiAwaDFtMiAwaDFtNiAwaDFtMSAwaDFtMiAwaDFtMiAwaDFtLTI5IDFoMm0xIDBoMm0xIDBoMm0xIDBoNG0xIDBoMW0xIDBoMm0yIDBoM20xIDBoMW0xIDBoM20tMjYgMWgybTIgMGgxbTIgMGgybTEgMGgxbTEgMGgzbTUgMGgxbTMgMGgxbS0yOCAxaDFtMSAwaDFtMyAwaDFtMSAwaDFtMSAwaDFtMyAwaDFtMiAwaDFtMyAwaDNtMSAwaDFtMSAwaDJtLTI4IDFoMm0yIDBoMW0xIDBoMm0yIDBoMm0zIDBoM20xIDBoMW0xIDBoMW0yIDBoMW0yIDBoMW0tMjggMWgybTEgMGgzbTMgMGgybTEgMGgxbTMgMGgybTMgMGg0bTEgMGgybS0yOSAxaDNtMSAwaDFtNCAwaDJtNCAwaDFtMSAwaDJtMSAwaDFtMSAwaDFtMSAwaDJtMSAwaDFtLTI0IDFoM20yIDBoNG0yIDBoM20yIDBoM20yIDBoMW0xIDBoMm0tMjggMWg0bTIgMGgybTEgMGgxbTIgMGgxbTIgMGgzbTEgMGgzbTIgMGgybTEgMGgxbS0yOSAxaDFtMSAwaDJtMiAwaDRtMSAwaDJtMSAwaDFtMSAwaDFtNCAwaDFtMSAwaDJtMiAwaDJtLTI4IDFoMW0yIDBoMW02IDBoN20xIDBoMm0xIDBoMm0xIDBoMW0xIDBoMW0tMjggMWgxbTEgMGgybTEgMGgzbTEgMGgxbTEgMGgxbTIgMGg0bTEgMGg2bS0xNyAxaDRtMiAwaDFtMSAwaDVtMyAwaDFtMSAwaDNtLTI5IDFoN20yIDBoMW0zIDBoMW0zIDBoNG0xIDBoMW0xIDBoMm0xIDBoMm0tMjkgMWgxbTUgMGgxbTIgMGg0bTIgMGgzbTEgMGgybTMgMGgybTEgMGgybS0yOSAxaDFtMSAwaDNtMSAwaDFtMSAwaDFtMSAwaDJtMyAwaDNtMiAwaDVtMiAwaDJtLTI5IDFoMW0xIDBoM20xIDBoMW0yIDBoMm0yIDBoMW0yIDBoMm01IDBoMm0xIDBoM20tMjkgMWgxbTEgMGgzbTEgMGgxbTEgMGgzbTEgMGgzbTQgMGgybTIgMGgzbTIgMGgxbS0yOSAxaDFtNSAwaDFtMiAwaDFtMSAwaDJtMSAwaDJtMSAwaDRtMSAwaDFtMSAwaDFtMiAwaDFtLTI4IDFoN20xIDBoMW01IDBoMW0xIDBoMm0xIDBoMm0zIDBoMW0yIDBoMiIvPjwvZz48L3N2Zz4K"  # QR code for APP_URL
ACC, BLUE, GREEN, AMBER, RED = "#e0115f", "#2f7bff", "#1fc77e", "#f5a524", "#ff4d6d"

st.markdown(f"""
<style>
:root{{--bg:{V['bg']};--panel:{V['panel']};--panel2:{V['panel2']};--line:{V['line']};--ink:{V['ink']};--mut:{V['mut']};
--soft:{V['soft']};--side:{V['side']};--input:{V['input']};--acc:{ACC};--blue:{BLUE};--green:{GREEN};--amber:{AMBER};--red:{RED}}}
.stApp,[data-testid="stAppViewContainer"]{{background:var(--bg)!important;color:var(--ink)}}
[data-testid="stHeader"]{{background:transparent!important}}
#MainMenu,footer,[data-testid="stDecoration"]{{visibility:hidden}}
.block-container{{padding-top:2.2rem;max-width:1280px}}
h1,h2,h3,h4,p,li,label,span,div{{color:inherit}}
.stApp h1,.stApp h2,.stApp h3{{color:var(--ink)!important;letter-spacing:-.02em}}
.stMarkdown p,.stMarkdown li{{color:var(--ink)}}
[data-testid="stSidebar"]{{background:var(--side)!important;border-right:1px solid var(--line)}}
[data-testid="stSidebar"] > div:first-child{{padding-top:1.2rem}}
[data-testid="stSidebar"] .stButton>button{{justify-content:flex-start;border-radius:999px;border:1px solid transparent;
  background:transparent;color:var(--mut);font-weight:600;padding:.45rem .9rem;transition:all .15s}}
[data-testid="stSidebar"] .stButton>button:hover{{background:var(--soft);color:var(--ink)}}
[data-testid="stSidebar"] .stButton>button[kind="primary"]{{background:var(--panel2);color:var(--ink);border-color:var(--line)}}
[data-testid="stWidgetLabel"] p,.stApp label{{color:var(--mut)!important;font-weight:600}}
[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="select"]>div,[data-baseweb="textarea"],.stTextArea textarea,.stDateInput input,.stNumberInput input{{
  background:var(--input)!important;color:var(--ink)!important;border-color:var(--line)!important;border-radius:12px!important}}
.stApp input,.stApp textarea{{color:var(--ink)!important;-webkit-text-fill-color:var(--ink)}}
[data-baseweb="select"] span,[data-baseweb="select"] div{{color:var(--ink)}}
.qr{{margin-top:16px;display:flex;gap:12px;align-items:center;padding:12px;border:1px solid var(--line);border-radius:16px;background:var(--panel)}}
.qr img{{width:92px;height:92px;border-radius:10px;background:#fff;flex:none}}
.qr b{{display:block;font-size:.85rem;color:var(--ink)}}.qr span{{font-size:.75rem;color:var(--mut)}}
[data-testid="stSelectbox"] div:has(> input),[data-testid="stSelectbox"] .react-aria-ComboBox>div,[data-testid="stSelectbox"] button{{background:var(--input)!important;color:var(--ink)!important;border-color:var(--line)!important}}
[data-testid="stSelectbox"] div:has(> input):focus-within{{border-color:var(--acc)!important}}
[data-testid="stSelectbox"] input::placeholder{{color:var(--mut)!important;-webkit-text-fill-color:var(--mut)}}
.react-aria-Popover,.react-aria-ListBox,[role="listbox"]{{background:var(--side)!important;color:var(--ink)!important;border-color:var(--line)!important}}
[role="option"]{{color:var(--ink)!important;background:transparent!important}}
[role="option"][data-focused],[role="option"]:hover,[role="option"][aria-selected="true"]{{background:var(--soft)!important}}
[data-testid="stVerticalBlockBorderWrapper"]{{background:var(--panel);border-color:var(--line)!important;border-radius:18px!important}}
[data-testid="stForm"]{{background:var(--panel);border:1px solid var(--line);border-radius:18px}}
.stTabs [data-baseweb="tab-list"]{{gap:.3rem;border-bottom:1px solid var(--line)}}
.stTabs [data-baseweb="tab"]{{color:var(--mut);border-radius:999px 999px 0 0;padding:.4rem .9rem}}
.stTabs [aria-selected="true"]{{color:var(--ink)!important}}
.stButton>button,.stFormSubmitButton>button{{border-radius:999px;font-weight:600}}
.stButton>button[kind="secondary"]{{background:var(--panel2);color:var(--ink);border-color:var(--line)}}
[data-testid="stExpander"] details{{background:var(--panel);border-color:var(--line);border-radius:18px}}
[data-testid="stExpander"] summary{{color:var(--ink)}}
[data-testid="stCaptionContainer"]{{color:var(--mut)!important}}
.stAlert{{border-radius:14px}}
[data-testid="stSidebar"] button div,[data-testid="stSidebar"] button p{{justify-content:flex-start!important;text-align:left!important;width:100%}}
[data-testid="stSidebar"] [data-testid="stBaseButton-tertiary"]{{color:var(--mut)!important;padding:.5rem .9rem;border-radius:999px}}
[data-testid="stSidebar"] [data-testid="stBaseButton-tertiary"]:hover{{background:var(--soft)!important;color:var(--ink)!important}}
[data-testid="stSidebar"] [data-testid="stBaseButton-primary"]{{background:var(--panel2)!important;color:var(--ink)!important;border:1px solid var(--line)!important;padding:.5rem .9rem;border-radius:999px}}
[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] p,[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] span{{color:var(--ink)!important}}
button[data-variant="segmented_control"]{{background:var(--panel)!important;border:1px solid var(--line)!important;transition:all .15s}}
button[data-variant="segmented_control"] p{{color:var(--mut)!important;font-weight:600}}
button[data-variant="segmented_control"]:hover{{background:var(--panel2)!important}}
button[data-variant="segmented_control"][aria-checked="true"]{{background:{ACC}!important;border-color:{ACC}!important}}
button[data-variant="segmented_control"][aria-checked="true"] p{{color:#fff!important}}
[data-testid="stButtonGroup"] button{{border-radius:999px!important;margin-right:6px;padding:.35rem 1rem}}
[data-testid="stButtonGroup"] > div{{gap:6px}}
[data-testid="stTab"],[data-testid="stTab"] p{{color:var(--mut)!important;opacity:1!important}}
[data-testid="stTab"][aria-selected="true"],[data-testid="stTab"][aria-selected="true"] p{{color:var(--ink)!important;font-weight:700}}
[data-testid="stToggle"] p,.stCheckbox p{{color:var(--ink)!important}}
[data-testid="stBaseButton-secondary"]{{background:var(--panel2)!important;color:var(--ink)!important;border-color:var(--line)!important}}
[data-testid="stBaseButton-secondary"] p{{color:var(--ink)!important}}
blockquote{{border-left:3px solid var(--line)!important;color:var(--mut)!important}}
@property --num {{syntax:'<integer>';initial-value:0;inherits:false}}
.cnt{{counter-reset:num var(--num)}}.cnt::after{{content:counter(num)}}
/* custom components */
.kick{{font-size:.78rem;color:var(--mut);font-weight:600;margin-bottom:2px}}
.ptitle{{display:flex;justify-content:space-between;align-items:flex-end;gap:12px;margin-bottom:18px}}
.ptitle h1{{font-size:2rem!important;margin:0!important;padding:0!important;font-weight:800}}
.chip{{display:inline-flex;align-items:center;gap:7px;border:1px solid var(--line);background:var(--panel);border-radius:999px;
  padding:6px 13px;font-size:.78rem;font-weight:700;color:var(--ink);white-space:nowrap}}
.chip i{{width:8px;height:8px;border-radius:50%;background:var(--green);display:inline-block}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:0 0 16px}}
.kpi{{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:16px 18px;display:flex;justify-content:space-between;align-items:center}}
.kpi small{{color:var(--mut);font-weight:600;font-size:.78rem}}
.kpi b{{display:block;font-size:1.9rem;line-height:1.15;font-weight:800;letter-spacing:-.02em}}
.ico{{width:42px;height:42px;border-radius:12px;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:1.05rem;flex:none}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:18px 20px;margin-bottom:16px}}
.card h3{{margin:0!important;padding:0!important;font-size:1.08rem!important;font-weight:800}}
.card .sub{{color:var(--mut);font-size:.8rem;margin:3px 0 12px}}
table.t{{width:100%;border-collapse:collapse;font-size:.9rem;border:0!important;margin:0!important}}
table.t th{{text-align:left;color:var(--mut);font-weight:600;font-size:.8rem;padding:9px 8px;border-bottom:1px solid var(--line)}}
table.t th,table.t td{{border-left:0!important;border-right:0!important;border-top:0!important;background:transparent!important}}
table.t td{{padding:11px 8px;border-bottom:1px solid var(--line);color:var(--ink);vertical-align:top}}
table.t tr:last-child td{{border-bottom:0}}
.badge{{display:inline-block;border-radius:8px;padding:2px 9px;font-size:.76rem;font-weight:700;white-space:nowrap}}
.b-red{{background:rgba(255,77,109,.16);color:{RED}}}.b-green{{background:rgba(31,199,126,.16);color:{GREEN}}}
.b-amber{{background:rgba(245,165,36,.16);color:{AMBER}}}.b-blue{{background:rgba(47,123,255,.16);color:{BLUE}}}
.b-grey{{background:var(--soft);color:var(--mut)}}
.bars .r{{display:grid;grid-template-columns:150px minmax(0,1fr) 54px;gap:12px;align-items:center;padding:7px 0;font-size:.86rem;font-weight:700}}
.bars .tr{{height:7px;border-radius:99px;background:var(--soft);overflow:hidden}}.bars .tr i{{display:block;height:100%;border-radius:99px}}
.bars .v{{text-align:right}}
.hero{{background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:34px 36px;display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:24px;margin-bottom:22px}}
.hero h2{{font-size:3.2rem!important;line-height:1.02!important;font-weight:850;margin:0 0 18px!important;padding:0!important}}
.hero h2 .grad{{background:linear-gradient(90deg,{ACC},#8b5cf6);-webkit-background-clip:text;background-clip:text;color:transparent}}
.hero p{{color:var(--mut)!important;font-size:1rem;max-width:560px}}
.tags span{{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:4px 12px;margin:10px 6px 0 0;font-size:.76rem;font-weight:700;color:var(--ink);background:var(--soft)}}
.mini{{border:1px solid var(--line);background:var(--panel2);border-radius:14px;padding:12px 14px;margin-bottom:10px;font-size:.88rem}}
.mini small{{display:block;color:var(--mut);font-size:.74rem;font-weight:600}}
.team{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}}
.mem{{display:flex;gap:12px;align-items:center;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px}}
.mem .av{{width:42px;height:42px;border-radius:12px;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800}}
.mem b{{display:block;font-size:.92rem}}.mem code{{background:none;color:var(--mut);font-size:.78rem;padding:0}}
.brand{{display:flex;gap:10px;align-items:center;padding:4px 4px 16px;margin-bottom:10px;border-bottom:1px solid var(--line)}}
.brand .lg{{width:38px;height:38px;border-radius:50%;background:radial-gradient(circle at 35% 35%,{ACC},#2b0b3f);border:1px solid var(--line)}}
.brand b{{display:block;color:var(--ink)}}.brand small{{color:var(--mut);font-size:.74rem}}
.idc{{background:linear-gradient(135deg,#0b1f4b,#1d0b3f);color:#fff;border-radius:20px;padding:22px;display:flex;gap:18px;align-items:center;border:1px solid var(--line);margin-bottom:14px}}
.idc .ph{{width:84px;height:104px;border-radius:14px;background:#e8edf8;color:#0b1f4b;display:flex;align-items:center;justify-content:center;font-size:1.9rem;font-weight:800;flex:none}}
.idc small{{color:#c9d4ee}}
.hint{{color:var(--mut);font-size:.8rem}}
@media(max-width:800px){{.hero{{grid-template-columns:1fr}}.hero h2{{font-size:2.3rem!important}}
.kpis{{grid-template-columns:1fr 1fr;gap:10px}}.kpi{{padding:12px 14px;align-items:flex-start}}.kpi .ico{{transform:scale(.8);transform-origin:top right}}
.kpi b{{font-size:1.3rem!important}}.qr{{display:none}}}}
</style>""", unsafe_allow_html=True)

from html import escape as esc
COLORS = [BLUE, ACC, GREEN, AMBER, "#8b5cf6", "#14b8a6", "#f97316", "#ec4899", "#6366f1", "#22c55e"]

def header(title, chip=None, kicker="CampusOne"):
    st.markdown(f'<div class="ptitle"><div><div class="kick">{kicker}</div><h1>{title}</h1></div>'
                f'{f"<span class=chip><i></i>{chip}</span>" if chip else ""}</div>', unsafe_allow_html=True)

import re as _re
def _num(v):
    """Wrap a plain integer (optionally with prefix/suffix) in a CSS counter so it can count up."""
    m = _re.fullmatch(r"([^0-9]*)([0-9][0-9,]*)([^0-9.]*)", str(v))
    if not m: return esc(str(v))
    n = int(m.group(2).replace(",", ""))
    return f'{esc(m.group(1))}<span class="cnt" style="--num:{n}"></span>{esc(m.group(3))}'

def kpis(items):
    """items: (label, value, icon_char, color)"""
    st.markdown('<div class="kpis">' + "".join(
        f'<div class="kpi"><div><small>{esc(l)}</small><b style="color:{c if hl else "var(--ink)"}">{_num(v)}</b></div>'
        f'<div class="ico" style="background:{c}">{i}</div></div>' for l, v, i, c, *rest in items for hl in [rest[0] if rest else False]) + '</div>',
        unsafe_allow_html=True)

def badge(text, kind="grey"): return f'<span class="badge b-{kind}">{esc(text)}</span>'

def table(cols, rows):
    """rows: list of lists; cells that start with '<span' are trusted HTML, others are escaped."""
    cell = lambda x: x if isinstance(x, str) and x.startswith("<span") else esc(str(x))
    return ('<table class="t"><tr>' + "".join(f"<th>{esc(c)}</th>" for c in cols) + "</tr>" +
            "".join("<tr>" + "".join(f"<td>{cell(x)}</td>" for x in r) + "</tr>" for r in rows) + "</table>")

def bars(items, maxv=None, fmt=lambda v: f"{v:g}"):
    """items: (label, value, color)"""
    m = maxv or max([v for _, v, _ in items] + [1])
    return '<div class="bars">' + "".join(
        f'<div class="r"><span>{esc(l)}</span><div class="tr"><i style="width:{v / m * 100:.0f}%;background:{c}"></i></div>'
        f'<span class="v">{fmt(v)}</span></div>' for l, v, c in items) + "</div>"

def card(title, sub, body):
    st.markdown(f'<div class="card"><h3>{title}</h3><div class="sub">{sub}</div>{body}</div>', unsafe_allow_html=True)

def stage_badge(s): return badge(STAGE_LABEL[s], "green" if s == "offer" else "red" if s == "rejected" else "amber")
def status_badge(s): return badge(s.capitalize(), "green" if s == "approved" else "red" if s == "rejected" else "amber")

# ================================================================= PAGES
def page_project():
    header("Project and team", "Prototype live · 3 roles · 6 modules")
    st.markdown(f"""
<div class="hero"><div>
  <h2>Campus life,<br><span class="grad">in one app</span></h2>
  <p>Students, professors and the PGP office share one platform for classes, assignments, leave, laundry,
  placements and a privacy-first digital ID, instead of scattered WhatsApp groups, emails, paper forms and notice boards.</p>
  <div class="tags"><span>Digital Transformation &amp; Emerging Technology</span><span>MBA group project · Group 8</span>
  <span>Track 1: vibe-coded campus app</span><span>Leave decision: days → hours</span></div>
</div><div>
  <div class="mini"><small>Next class · 09:00</small>Digital Transformation &amp; ET · <b>CR-3</b></div>
  <div class="mini"><small>Leave · PGP Office</small>Approved in 3 hours {badge("Approved", "green")}</div>
  <div class="mini"><small>Placement · Northwind Consulting</small>Applications close in 2 days {badge("Shortlisted", "amber")}</div>
  <div class="mini"><small>ID card · access log</small>Opened for a hostel check, visible to the student {badge("Logged", "blue")}</div>
</div></div>""", unsafe_allow_html=True)
    nl = q("SELECT COUNT(*) c FROM leaves")[0]["c"]; nb = q("SELECT COUNT(*) c FROM laundry")[0]["c"]; na = q("SELECT COUNT(*) c FROM applications")[0]["c"]
    kpis([("Students (simulated)", len(STUDENTS), "◎", BLUE), ("Leave requests handled", nl, "✓", GREEN),
          ("Laundry bookings", nb, "◷", ACC), ("Placement applications", na, "★", AMBER)])
    st.markdown(f'<div class="ptitle"><h3 style="margin:0">Team</h3><span class="hint">{len(TEAM)} members</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="team">' + "".join(
        f'<div class="mem"><div class="av" style="background:{COLORS[i % len(COLORS)]}">{initials(n)}</div><div><b>{esc(n)}</b><code>{r}</code></div></div>'
        for i, (n, r) in enumerate(TEAM)) + "</div>", unsafe_allow_html=True)


def page_problem():
    header("Problem and journey", "Observed on campus")
    kpis([("Channels students juggle", "5+", "≡", BLUE), ("Leave decision today", "1–3 days", "⧗", RED, True),
          ("Live data for the office", "None", "?", AMBER), ("With CampusOne", "1 app", "✓", GREEN, True)])
    card("Where a student's day is scattered today", "The siloed-architecture problem from our enterprise architecture session", table(
        ["Need", "Today", "Pain"],
        [["Class schedule and venue changes", "WhatsApp groups, email", badge("Missed updates", "red")],
         ["Assignments and feedback", "LMS for submissions, notices and feedback in other channels", badge("Scattered", "amber")],
         ["Leave applications", "Paper or email to the office", badge("Days of waiting", "red")],
         ["Laundry and mess", "Notice boards, first come first served", badge("Queues, disputes", "amber")],
         ["Placements", "Mails and sheets for deadlines and dates", badge("Missed deadlines", "red")]]))
    a, b = st.columns(2)
    with a:
        card("Applying for leave: today", "Customer journey without CampusOne", table(["Stage", "What happens", "Feeling"], [
            ["Find the form", "Ask seniors or the office", badge("Confused", "amber")],
            ["Fill and sign", "Print, fill, get a signature", badge("Annoyed", "amber")],
            ["Submit", "Walk to the office in working hours", badge("Frustrated", "red")],
            ["Wait", "No status; follow up by email", badge("Anxious", "red")],
            ["Decision", "About 1 to 3 days", badge("Relieved or upset", "grey")]]))
    with b:
        card("Applying for leave: with CampusOne", "Same journey in the app", table(["Stage", "What happens", "Feeling"], [
            ["Open app", "Leave section", badge("Easy", "green")],
            ["Fill form", "Dates, type, reason on the phone", badge("Quick", "green")],
            ["Submit", "Instant, from anywhere", badge("Confident", "green")],
            ["Track", "Pending, approved or rejected, live", badge("Informed", "green")],
            ["Decision", "Office decides in the app with a remark", badge("Satisfied", "green")]]))


# ----------------------------------------------------------------- live app
def pick(label, options, key, fmt=str, default=None):
    """Smooth segmented picker that never returns None."""
    val = st.segmented_control(label, options, format_func=fmt, key=key, default=default if default is not None else options[0])
    return val if val is not None else (default if default is not None else options[0])


def student_today(sid):
    wd = today().weekday(); classes = TIMETABLE[wd]; n = mins_now()
    nxt = next((c for c in classes if n < hm(c[1])), None)
    mine = {s["assignment_id"] for s in q("SELECT assignment_id FROM submissions WHERE student=?", (sid,))}
    due = [x for x in q("SELECT * FROM assignments ORDER BY due") if x["id"] not in mine and days_to(x["due"]) >= 0]
    kpis([("Next class", nxt[0] if nxt else "Done", "◷", BLUE), ("Venue", nxt[3] if nxt else "–", "⌖", ACC),
          ("Tasks due", len(due), "!", AMBER), ("Placement", placement_status(sid), "★", GREEN)])
    a, b = st.columns([3, 2])
    with a:
        card("Today's classes", today().strftime("%A, %d %B"),
             table(["Time", "Course", "Venue", "Faculty"],
                   [[f"{c[0]}–{c[1]}", c[2], c[3], c[4]] for c in classes]) if classes else '<span class="hint">No classes today.</span>')
        card("Due soon", "Assignments you haven't submitted",
             table(["Assignment", "Course", "Due"], [[x["title"], x["course"], badge(due_text(x["due"]), "red" if days_to(x["due"]) <= 1 else "amber")] for x in due[:4]])
             if due else '<span class="hint">Nothing pending.</span>')
    with b:
        rows = []
        for i, (meal, s0, s1) in enumerate(MEALS):
            rows.append([meal, f"{s0}–{s1}", MENU[wd][i], badge("Now", "green") if hm(s0) <= n < hm(s1) else ""])
        card("Mess menu", "Today", table(["Meal", "Time", "Menu", ""], rows))
        ln = q("SELECT * FROM laundry WHERE student=? AND day>=? ORDER BY day,hour LIMIT 1", (sid, today().isoformat()))
        lv = q("SELECT * FROM leaves WHERE student=? ORDER BY id DESC LIMIT 1", (sid,))
        card("My status", "Live from the shared database", table(["", ""], [
            ["Laundry", f"{fmt(ln[0]['day'])}, {ln[0]['hour']:02d}:00 · machine {ln[0]['machine']}" if ln else "No booking"],
            ["Latest leave", status_badge(lv[0]["status"]) if lv else "None"],
            ["Placement", badge(placement_status(sid), "green" if placement_status(sid) == "Placed" else "blue")]]))


def student_assignments(sid):
    for x in q("SELECT * FROM assignments ORDER BY due"):
        sub = q("SELECT * FROM submissions WHERE assignment_id=? AND student=?", (x["id"], sid))
        with st.container(border=True):
            st.markdown(f"**{esc(x['title'])}** &nbsp; {badge('Submitted', 'green') if sub else badge(due_text(x['due']), 'amber')}"
                        f"<div class='hint'>{esc(x['course'])} · {esc(x['prof'])}</div>", unsafe_allow_html=True)
            if x["descr"]: st.caption(x["descr"])
            if sub:
                st.markdown(f"**Your submission:** {esc(sub[0]['content'])}")
                st.markdown(f"**Professor's comment:** {esc(sub[0]['comment'])}" if sub[0]["comment"] else "<span class='hint'>Awaiting feedback.</span>", unsafe_allow_html=True)
            else:
                txt = st.text_area("Your submission (link or note)", key=f"sub{x['id']}", height=80)
                if st.button("Submit", key=f"sb{x['id']}", type="primary"):
                    if txt.strip():
                        run("INSERT OR REPLACE INTO submissions VALUES(?,?,?,?,'')", (x["id"], sid, txt.strip(), ts())); st.rerun()
                    else:
                        st.warning("Write something before submitting.")


def student_leave(sid):
    with st.form("leave", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        f = c1.date_input("From", today()); t = c2.date_input("To", today())
        typ = c3.selectbox("Type", ["Medical", "Family", "Placement / internship", "Personal"])
        reason = st.text_area("Reason (only the PGP office sees this)", height=80)
        if st.form_submit_button("Submit application", type="primary"):
            if t < f: st.error("The end date must be on or after the start date.")
            elif not reason.strip(): st.error("Add a short reason.")
            else:
                run("INSERT INTO leaves(student,from_d,to_d,type,reason,status,remark,applied) VALUES(?,?,?,?,?,'pending','',?)",
                    (sid, f.isoformat(), t.isoformat(), typ, reason.strip(), ts()))
                st.success("Sent to the PGP office.")
    rows = q("SELECT * FROM leaves WHERE student=? ORDER BY id DESC", (sid,))
    card("My applications", "Status updates live when the office decides",
         table(["Dates", "Type", "Status", "Office remark"], [[f"{fmt(l['from_d'])} – {fmt(l['to_d'])}", l["type"], status_badge(l["status"]), l["remark"] or "–"] for l in rows])
         if rows else '<span class="hint">No applications yet.</span>')


def student_laundry(sid):
    st.markdown("<span class='hint'>Hostel laundry room · 2 machines · 1-hour slots · at most 2 upcoming bookings per student</span>", unsafe_allow_html=True)
    days = [today() + dt.timedelta(days=i) for i in range(7)]
    day = pick("Day", days, "lday", fmt=lambda d: "Today" if d == today() else d.strftime("%a %d"))
    booked = {(r["hour"], r["machine"]): r["student"] for r in q("SELECT * FROM laundry WHERE day=?", (day.isoformat(),))}
    upcoming = q("SELECT COUNT(*) c FROM laundry WHERE student=? AND day>=?", (sid, today().isoformat()))[0]["c"]
    with st.container(border=True):
        hdr = st.columns([1, 2, 2]); hdr[0].caption("Time"); hdr[1].caption("Machine 1"); hdr[2].caption("Machine 2")
        for h in HOURS:
            cols = st.columns([1, 2, 2]); cols[0].markdown(f"**{h:02d}:00**")
            for m in (1, 2):
                who = booked.get((h, m)); past = day == today() and h <= now().hour
                if who == sid:
                    if cols[m].button("Yours · cancel", key=f"l{h}{m}", width="stretch"):
                        run("DELETE FROM laundry WHERE day=? AND hour=? AND machine=?", (day.isoformat(), h, m)); st.rerun()
                elif who or past:
                    cols[m].button("Booked" if who else "Closed", key=f"l{h}{m}", disabled=True, width="stretch")
                elif cols[m].button("Free · book", key=f"l{h}{m}", type="primary", width="stretch"):
                    if upcoming >= 2: st.toast("Fair-use rule: at most 2 upcoming bookings.")
                    else:
                        try:
                            run("INSERT INTO laundry VALUES(?,?,?,?,?)", (day.isoformat(), h, m, sid, ts())); st.rerun()
                        except sqlite3.IntegrityError:
                            st.toast("Someone just booked this slot. Pick another.")


def timeline(c):
    steps = [("Applications close", c["deadline"]), ("Pre-placement talk", c["ppt"]), ("Online test", c["test"]), ("Interviews", c["intv"])]
    return "  \n".join((f"~~{fmt(d)} · {l}~~" if days_to(d) < 0 else f"**{fmt(d)}** · {l}") for l, d in steps if d)


def student_placement(sid):
    mine = {x["company_id"]: x for x in q("SELECT * FROM applications WHERE student=?", (sid,))}
    comps = q("SELECT * FROM companies"); comps.sort(key=lambda c: (days_to(c["deadline"]) < 0, c["deadline"]))
    kpis([("My placement status", placement_status(sid), "★", GREEN, True), ("My applications", len(mine), "✎", BLUE),
          ("Companies open", sum(days_to(c["deadline"]) >= 0 for c in comps), "◎", AMBER)])
    for c in comps:
        with st.container(border=True):
            a, b = st.columns([3, 2])
            closed = days_to(c["deadline"]) < 0
            tag = stage_badge(mine[c["id"]]["stage"]) if c["id"] in mine else badge("Closed", "grey") if closed else badge(f"Closes {fmt(c['deadline'])}", "amber")
            a.markdown(f"**{esc(c['name'])}** &nbsp; {tag}<div class='hint'>{esc(c['role'])} · ₹{c['ctc']:g} LPA · {esc(c['loc'])}</div>"
                       f"<div class='hint'>Eligibility: {esc(c['elig'])}</div>", unsafe_allow_html=True)
            b.markdown(timeline(c))
            if c["id"] not in mine and not closed and a.button("Apply", key=f"ap{c['id']}", type="primary"):
                run("INSERT OR IGNORE INTO applications VALUES(?,?,'applied',?)", (c["id"], sid, ts())); st.rerun()


def student_id(sid):
    s = STUDENTS[sid]; masked = s["roll"][:-3] + "•" + s["roll"][-2:]
    a, b = st.columns([1, 1])
    with a:
        st.markdown(f"""<div class="idc"><div class="ph">{initials(s['name'])}</div><div><small>Student identity card</small>
          <h3 style="color:#fff!important;margin:2px 0!important">{esc(s['name'])}</h3><div>{esc(s['prog'])}</div><div>Roll {masked}</div>
          <small>Valid till Apr 2027 · verify with the PGP office</small></div></div>""", unsafe_allow_html=True)
        show = st.toggle("Show my restricted details", key=f"own{sid}")
        card("Restricted details", "Not printed on the card. Only you, and staff who record a purpose, can open them.",
             table(["Field", "Value"], [[label, s[k] if show else badge("Restricted", "grey")] for k, label in PRIVATE]))
    with b:
        log = q("SELECT by_whom,purpose,at FROM id_access_log WHERE student=? ORDER BY id DESC", (sid,))
        card("Who viewed my details", "Every access is logged with its purpose (DPDP transparency)",
             table(["Who", "Purpose", "When"], [[l["by_whom"], l["purpose"], l["at"][:16].replace("T", " ")] for l in log])
             if log else '<span class="hint">Nobody has opened your restricted details.</span>')


def prof_today():
    classes = [c for c in TIMETABLE[today().weekday()] if c[4] == PROF]
    kpis([("Your classes today", len(classes), "◷", BLUE),
          ("Assignments posted", len(q("SELECT id FROM assignments WHERE prof=?", (PROF,))), "✎", ACC)])
    card("Your classes", today().strftime("%A, %d %B"),
         table(["Time", "Course", "Venue"], [[f"{c[0]}–{c[1]}", c[2], c[3]] for c in classes]) if classes else '<span class="hint">No classes today.</span>')


def prof_assignments():
    with st.form("post", clear_on_submit=True):
        c1, c2 = st.columns(2)
        course = c1.selectbox("Course", PROF_COURSES); due = c2.date_input("Due date", today() + dt.timedelta(days=7))
        title = st.text_input("Title"); descr = st.text_area("Instructions", height=80)
        if st.form_submit_button("Post to students", type="primary"):
            if title.strip():
                run("INSERT INTO assignments(course,title,due,descr,prof,posted) VALUES(?,?,?,?,?,?)", (course, title.strip(), due.isoformat(), descr.strip(), PROF, ts()))
                st.success("Posted. Students see it now.")
            else:
                st.error("Add a title.")
    for x in q("SELECT * FROM assignments WHERE prof=? ORDER BY id DESC", (PROF,)):
        subs = q("SELECT * FROM submissions WHERE assignment_id=?", (x["id"],))
        with st.container(border=True):
            st.markdown(f"**{esc(x['title'])}** &nbsp; {badge(f'{len(subs)}/{len(STUDENTS)} submitted', 'blue')}"
                        f"<div class='hint'>{esc(x['course'])} · due {fmt(x['due'])}</div>", unsafe_allow_html=True)
            st.markdown(bars([("Submitted", len(subs), ACC)], maxv=len(STUDENTS), fmt=lambda v: f"{v / len(STUDENTS) * 100:.0f}%"), unsafe_allow_html=True)
            subs.sort(key=lambda r: r["submitted"], reverse=True)
            if len(subs) > 5: st.markdown(f"<span class='hint'>Latest 5 of {len(subs)} submissions</span>", unsafe_allow_html=True)
            for s in subs[:5]:
                st.markdown(f"**{STUDENTS[s['student']]['name']}:** {esc(s['content'])}")
                c1, c2 = st.columns([4, 1])
                cm = c1.text_input("Comment", value=s["comment"], key=f"cm{x['id']}{s['student']}", label_visibility="collapsed", placeholder="Feedback for the student")
                if c2.button("Save", key=f"cs{x['id']}{s['student']}", width="stretch"):
                    run("UPDATE submissions SET comment=? WHERE assignment_id=? AND student=?", (cm, x["id"], s["student"])); st.toast("Comment saved.")


def office_leave():
    pend = q("SELECT * FROM leaves WHERE status='pending' ORDER BY id")
    kpis([("Pending requests", len(pend), "!", AMBER, True), ("Decided", q("SELECT COUNT(*) c FROM leaves WHERE status!='pending'")[0]["c"], "✓", GREEN)])
    for l in pend:
        with st.container(border=True):
            st.markdown(f"**{STUDENTS[l['student']]['name']}** &nbsp; {badge(l['type'], 'amber')}"
                        f"<div class='hint'>{fmt(l['from_d'])} – {fmt(l['to_d'])}</div>", unsafe_allow_html=True)
            st.markdown(f"> {esc(l['reason'])}")
            rm = st.text_input("Remark (visible to the student)", key=f"rm{l['id']}")
            c1, c2, _ = st.columns([1, 1, 4])
            for col, label, status in ((c1, "Approve", "approved"), (c2, "Reject", "rejected")):
                if col.button(label, key=f"{status}{l['id']}", type="primary" if status == "approved" else "secondary", width="stretch"):
                    run("UPDATE leaves SET status=?, remark=?, decided=? WHERE id=?", (status, rm, ts(), l["id"])); st.rerun()
    done = q("SELECT * FROM leaves WHERE status!='pending' ORDER BY decided DESC LIMIT 15")
    card("Decided", "Latest 15, most recent first", table(["Student", "Dates", "Type", "Status", "Remark"],
         [[STUDENTS[l["student"]]["name"], f"{fmt(l['from_d'])} – {fmt(l['to_d'])}", l["type"], status_badge(l["status"]), l["remark"] or "–"] for l in done])
         if done else '<span class="hint">Nothing decided yet.</span>')


def office_placements():
    with st.expander("Add a company"):
        with st.form("co", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            name = c1.text_input("Company"); role = c2.text_input("Role"); ctc = c3.number_input("CTC (₹ lakh per year)", 0.0, 100.0, 12.0, 0.5)
            loc = c1.text_input("Location"); elig = c2.text_input("Eligibility")
            deadline = c3.date_input("Applications close", today() + dt.timedelta(days=5))
            ppt = c1.date_input("Pre-placement talk", today() + dt.timedelta(days=6))
            test = c2.date_input("Online test", today() + dt.timedelta(days=7))
            intv = c3.date_input("Interviews", today() + dt.timedelta(days=9))
            if st.form_submit_button("Open applications", type="primary"):
                if name.strip() and role.strip():
                    run("INSERT INTO companies(name,role,ctc,loc,elig,deadline,ppt,test,intv) VALUES(?,?,?,?,?,?,?,?,?)",
                        (name.strip(), role.strip(), ctc, loc, elig, deadline.isoformat(), ppt.isoformat(), test.isoformat(), intv.isoformat()))
                    st.success("Applications are open.")
                else:
                    st.error("Company and role are required.")
    comps = q("SELECT * FROM companies ORDER BY deadline DESC")
    rows = []
    for c in comps:
        apps = q("SELECT stage FROM applications WHERE company_id=?", (c["id"],))
        cnt = {k: sum(x["stage"] == k for x in apps) for k in STAGES}
        rows.append([c["name"], f"₹{c['ctc']:g} LPA", fmt(c["deadline"]), len(apps), cnt["shortlisted"] + cnt["interview"],
                     badge(str(cnt["offer"]), "green") if cnt["offer"] else "0",
                     badge("Open", "amber") if days_to(c["deadline"]) >= 0 else badge("Closed", "grey")])
    card("Placement season", f"{len(comps)} companies · simulated",
         table(["Company", "CTC", "Closes", "Applied", "In process", "Offers", "Status"], rows))
    cid = st.selectbox("Manage applicants for", [c["id"] for c in comps], format_func=lambda i: next(c["name"] for c in comps if c["id"] == i))
    c = next(c for c in comps if c["id"] == cid)
    apps = q("SELECT * FROM applications WHERE company_id=? ORDER BY applied", (cid,))
    with st.container(border=True):
        st.markdown(f"**{esc(c['name'])}** &nbsp; {badge(f'{len(apps)} applied', 'blue')}"
                    f"<div class='hint'>{esc(c['role'])} · ₹{c['ctc']:g} LPA · {esc(c['loc'])} · closes {fmt(c['deadline'])}</div>", unsafe_allow_html=True)
        if len(apps) > 20: st.markdown(f"<span class='hint'>Showing 20 of {len(apps)} applicants</span>", unsafe_allow_html=True)
        for x in apps[:20]:
            c1, c2 = st.columns([2, 2])
            c1.markdown(f"{STUDENTS[x['student']]['name']} &nbsp; {stage_badge(x['stage'])}", unsafe_allow_html=True)
            new = c2.selectbox("Stage", STAGES, index=STAGES.index(x["stage"]), format_func=STAGE_LABEL.get,
                               key=f"st{cid}{x['student']}", label_visibility="collapsed")
            if new != x["stage"]:
                run("UPDATE applications SET stage=? WHERE company_id=? AND student=?", (new, cid, x["student"])); st.rerun()


def office_id_check():
    st.markdown("<span class='hint'>Restricted details open only with a purpose, show for 60 seconds, and every access is logged and shown to the student.</span>", unsafe_allow_html=True)
    with st.container(border=True):
        c1, c2 = st.columns(2)
        sid = c1.selectbox("Student", list(STUDENTS), format_func=lambda k: STUDENTS[k]["name"])
        purpose = c2.selectbox("Purpose", ["", "Medical emergency", "Hostel or security check", "Exam hall verification", "Placement document check"],
                               format_func=lambda p: p or "Choose a purpose")
        if st.button("Reveal for 60 seconds", type="primary"):
            if not purpose: st.error("Choose a purpose first. Access without a purpose is not allowed.")
            else:
                run("INSERT INTO id_access_log(student,purpose,by_whom,at) VALUES(?,?,'PGP Office',?)", (sid, purpose, ts()))
                st.session_state["reveal"] = (sid, now() + dt.timedelta(seconds=60))
        rv = st.session_state.get("reveal")
        if rv and now() < rv[1]:
            s = STUDENTS[rv[0]]
            st.warning(f"Showing restricted details for {s['name']} until {rv[1].strftime('%H:%M:%S')}. This access has been logged.")
            st.markdown(table(["Field", "Value"], [[label, s[k]] for k, label in PRIVATE]), unsafe_allow_html=True)
    log = q("SELECT * FROM id_access_log ORDER BY id DESC LIMIT 20")
    card("Access log", "Who opened whose details, why and when",
         table(["Student", "Purpose", "By", "When"], [[STUDENTS[l["student"]]["name"], l["purpose"], l["by_whom"], l["at"][:16].replace("T", " ")] for l in log]))


def page_app():
    header("Live app", "Shared database · simulated term")
    st.markdown("<span class='hint'>In production, institute single sign-on decides your role. Here you pick it.</span>", unsafe_allow_html=True)
    role = pick("Sign in as", ["Student", "Professor", "PGP Office"], "role")
    if role == "Student":
        sid = st.selectbox("Student (type to search 120 simulated students)", list(STUDENTS), key="stu",
                           format_func=lambda k: f"{STUDENTS[k]['name']} · {STUDENTS[k]['prog'][-5:]} · {STUDENTS[k]['roll']}")
        tabs = st.tabs(["Today", "Assignments", "Placement", "Leave", "Laundry", "ID card"])
        with tabs[0]: student_today(sid)
        with tabs[1]: student_assignments(sid)
        with tabs[2]: student_placement(sid)
        with tabs[3]: student_leave(sid)
        with tabs[4]: student_laundry(sid)
        with tabs[5]: student_id(sid)
    elif role == "Professor":
        st.markdown(f"<span class='hint'>Signed in as <b>{PROF}</b></span>", unsafe_allow_html=True)
        tabs = st.tabs(["Today", "Assignments"])
        with tabs[0]: prof_today()
        with tabs[1]: prof_assignments()
    else:
        tabs = st.tabs(["Leave approvals", "Placements", "ID check"])
        with tabs[0]: office_leave()
        with tabs[1]: office_placements()
        with tabs[2]: office_id_check()
    st.button("Refresh to see others' changes", icon=":material/refresh:")
USE_CASE = """
digraph G { rankdir=LR; nodesep=0.25; ranksep=0.9; node [fontname="Helvetica", fontsize=13];
  Student [shape=box, style="rounded,filled", fillcolor="#0b1f4b", fontcolor=white, width=1.3, height=0.6];
  Professor [shape=box, style="rounded,filled", fillcolor="#0b1f4b", fontcolor=white, width=1.3, height=0.6];
  Office [label="PGP Office", shape=box, style="rounded,filled", fillcolor="#0b1f4b", fontcolor=white, width=1.3, height=0.6];
  subgraph cluster_s { label="CampusOne system"; style="dashed,rounded"; margin=18;
    node [shape=ellipse, style=filled, fillcolor="#EEEDFE", fontcolor="#26215C", width=2.6];
    a1[label="View timetable and venue"]; a2[label="View mess menu"]; a3[label="Submit assignment"]; a4[label="Apply for leave"];
    a5[label="Book laundry slot"]; a6[label="View ID card and access log"]; a7[label="Apply to company"]; a8[label="Track placement stage"];
    node [fillcolor="#E1F5EE", fontcolor="#04342C"];
    b1[label="Post assignment"]; b2[label="Review and comment"];
    c1[label="Approve or reject leave"]; c2[label="Post company and dates"]; c3[label="Update applicant stage"];
    c4[label="Reveal ID with purpose"]; c5[label="View KPI dashboard"];
  }
  Student -> {a1 a2 a3 a4 a5 a6 a7 a8} [arrowhead=none];
  a1 -> b1 [style=invis]; a2 -> b2 [style=invis]; a3 -> c1 [style=invis]; a4 -> c2 [style=invis];
  a5 -> c3 [style=invis]; a6 -> c4 [style=invis]; a7 -> c5 [style=invis];
  {b1 b2} -> Professor [arrowhead=none];
  {c1 c2 c3 c4 c5} -> Office [arrowhead=none];
}"""

ER = """
digraph ER { rankdir=LR; node [shape=record, fontname="Helvetica", fontsize=10, style=filled, fillcolor="#f4f6fb"];
  STUDENT [label="{STUDENT|student_id PK\\lname\\lroll_no\\ldob (restricted)\\lphone (restricted)\\lhostel_room (restricted)\\l}"];
  PROFESSOR [label="{PROFESSOR|prof_id PK\\lname\\ldepartment\\l}"];
  STAFF [label="{STAFF|staff_id PK\\lname\\loffice_role\\l}"];
  COURSE [label="{COURSE|course_id PK\\lprof_id FK\\ltitle\\l}"];
  CLASS_SESSION [label="{CLASS_SESSION|session_id PK\\lcourse_id FK\\lvenue\\lweekday, time\\l}"];
  ASSIGNMENT [label="{ASSIGNMENT|assignment_id PK\\lcourse_id FK\\ltitle\\ldue_date\\l}"];
  SUBMISSION [label="{SUBMISSION|assignment_id FK\\lstudent_id FK\\lcontent\\lcomment\\l}"];
  LEAVE_REQUEST [label="{LEAVE_REQUEST|leave_id PK\\lstudent_id FK\\lstaff_id FK\\ldates, type\\lreason (restricted)\\lstatus\\l}"];
  LAUNDRY_BOOKING [label="{LAUNDRY_BOOKING|day+hour+machine PK\\lstudent_id FK\\l}"];
  COMPANY [label="{COMPANY|company_id PK\\lname, role, ctc\\lapply_deadline\\l}"];
  DRIVE_EVENT [label="{DRIVE_EVENT|event_id PK\\lcompany_id FK\\ltype, date\\l}"];
  APPLICATION [label="{APPLICATION|company_id FK\\lstudent_id FK\\lstage\\l}"];
  ID_ACCESS_LOG [label="{ID_ACCESS_LOG|log_id PK\\lstudent_id FK\\lstaff_id FK\\lpurpose, time\\l}"];
  edge [fontname="Helvetica", fontsize=9, arrowhead=crow, arrowtail=tee, dir=both];
  PROFESSOR -> COURSE [label="teaches"]; COURSE -> CLASS_SESSION; COURSE -> ASSIGNMENT;
  ASSIGNMENT -> SUBMISSION; STUDENT -> SUBMISSION; STUDENT -> LEAVE_REQUEST; STAFF -> LEAVE_REQUEST [label="decides"];
  STUDENT -> LAUNDRY_BOOKING; COMPANY -> DRIVE_EVENT; COMPANY -> APPLICATION; STUDENT -> APPLICATION;
  STUDENT -> ID_ACCESS_LOG [label="subject of"]; STAFF -> ID_ACCESS_LOG [label="performs"];
}"""

DATA_FLOW = """
digraph D { rankdir=LR; node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11, fillcolor="#f4f6fb"];
  erp[label="Institute ERP\\nmaster records"]; users[label="Students, faculty, office\\ndaily inputs"];
  rec[label="Recruiters\\njobs, schedules"]; sso[label="SSO\\nidentity, role"];
  subgraph cluster_c { label="CampusOne"; fontcolor="#3C3489"; style="rounded,filled"; fillcolor="#EEEDFE";
    acc[label="Access check\\nrole + purpose", fillcolor="#E1F5EE"]; svc[label="Module services", fillcolor="#E1F5EE"];
    dbn[label="Database\\n+ audit log", fillcolor="#E1F5EE"]; acc -> svc -> dbn; }
  {erp users rec sso} -> acc;
  views[label="Role-based screens"]; notif[label="Notifications"]; kpi[label="KPI dashboard"]; sync[label="ERP sync, archive,\\nscheduled deletion"];
  dbn -> {views notif kpi sync};
}"""

DECISION = """
digraph T { node [fontname="Helvetica", fontsize=11, shape=box, style="rounded,filled", fillcolor="#f4f6fb"];
  r[label="User request"];
  q1[label="Signed in via SSO?", fillcolor="#EEEDFE"]; q2[label="Role allowed?", fillcolor="#EEEDFE"];
  q3[label="Restricted data?", fillcolor="#EEEDFE"]; q4[label="Business rule ok?\\n(deadline, slot, limit)", fillcolor="#EEEDFE"];
  n1[label="Send to login", fillcolor="#FAECE7"]; n2[label="Deny and log", fillcolor="#FAECE7"]; n4[label="Show reason", fillcolor="#FAECE7"];
  p1[label="Require purpose\\n(blocked if none)"]; p2[label="Show 60 s, log access\\n(student sees it)"];
  s1[label="Save to database"]; s2[label="Notify, update KPIs"];
  r -> q1; q1 -> n1 [label="No"]; q1 -> q2 [label="Yes"]; q2 -> n2 [label="No"]; q2 -> q3 [label="Yes"];
  q3 -> p1 [label="Yes"]; p1 -> p2; q3 -> q4 [label="No"]; q4 -> n4 [label="No"]; q4 -> s1 [label="Yes"]; s1 -> s2;
}"""



def themed(dot):
    ink, mut = ("#e8ecf5", "#9aa3b8") if DARK else ("#0b1f4b", "#5a6b8c")
    i = dot.index("{") + 1
    return dot[:i] + f' bgcolor="transparent"; size="11,7"; fontcolor="{ink}"; edge [color="{mut}", fontcolor="{mut}"]; ' + dot[i:]


def page_architecture():
    header("Architecture", "Use case · ER · data flow · decision tree")
    card("One shared core", "Enterprise architecture's 'desired result'",
         '<p style="margin:0">Layers: user interface → module services (microservice-style: timetable, assignments, leave, laundry, '
         'placements, ID) → database with audit log → cloud hosting, connected to institute systems (ERP, Moodle LMS, single sign-on) through APIs.</p>')
    t = st.tabs(["Use case", "ER diagram", "Data flow", "Decision tree"])
    with t[0]:
        st.graphviz_chart(themed(USE_CASE), width="stretch")
        st.caption("Every use case includes sign-in via institute SSO. Reveal ID with purpose includes Log access, which the student sees as \"Who viewed my details\".")
    with t[1]: st.graphviz_chart(themed(ER), width="content")
    with t[2]: st.graphviz_chart(themed(DATA_FLOW), width="content")
    with t[3]:
        st.graphviz_chart(themed(DECISION), width="content")
        st.caption("The prototype enforces everything from 'Restricted data?' down. Single sign-on and role checks are simulated by the role picker.")


def page_kpis():
    header("KPIs and ROI", f"Simulated term · {len(STUDENTS)} students")
    leaves = q("SELECT * FROM leaves"); decided = [l for l in leaves if l["decided"]]
    hrs = [(dt.datetime.fromisoformat(l["decided"]) - dt.datetime.fromisoformat(l["applied"])).total_seconds() / 3600 for l in decided]
    assigns = q("SELECT * FROM assignments"); subs = q("SELECT * FROM submissions")
    week = [(today() + dt.timedelta(days=i)).isoformat() for i in range(7)]
    lcount = {r["day"]: r["n"] for r in q(f"SELECT day, COUNT(*) n FROM laundry WHERE day IN ({','.join('?' * 7)}) GROUP BY day", week)}
    placed = sum(placement_status(s) == "Placed" for s in STUDENTS)
    kpis([("Pending leave", sum(l["status"] == "pending" for l in leaves), "!", AMBER),
          ("Avg leave decision", f"{sum(hrs) / len(hrs):.0f} h" if hrs else "–", "⧗", BLUE, True),
          ("Submission rate", f"{len(subs) / (len(assigns) * len(STUDENTS)) * 100:.0f}%" if assigns else "0%", "✎", ACC),
          ("Students placed", f"{placed / len(STUDENTS) * 100:.0f}%", "★", GREEN, True)])
    a, b = st.columns(2)
    apps = q("SELECT stage FROM applications")
    reached = {"applied": {"applied", "shortlisted", "interview", "offer", "rejected"}, "shortlisted": {"shortlisted", "interview", "offer"},
               "interview": {"interview", "offer"}, "offer": {"offer"}}
    funnel = [(STAGE_LABEL[s], sum(x["stage"] in reached[s] for x in apps), c) for s, c in zip(STAGES[:4], [BLUE, "#8b5cf6", AMBER, GREEN])]
    with a: card("Placement funnel", "Applications reaching each stage", bars(funnel))
    with b: card("Laundry bookings", "Next 7 days", bars([(dt.date.fromisoformat(d).strftime("%a %d"), lcount.get(d, 0), ACC) for d in week], maxv=max(list(lcount.values()) + [2])))
    # weekly leave volume and decision-time buckets
    wk = {}
    for l in leaves:
        w = (today() - dt.datetime.fromisoformat(l["applied"]).date()).days // 7
        if w < 8: wk[w] = wk.get(w, 0) + 1
    buckets = [("Under 2 h", 0, 2), ("2–6 h", 2, 6), ("6–12 h", 6, 12), ("12–24 h", 12, 24), ("Over 24 h", 24, 1e9)]
    hourly = q("SELECT hour, COUNT(*) n FROM laundry WHERE day<? AND day>=? GROUP BY hour", (today().isoformat(), (today() - dt.timedelta(days=30)).isoformat()))
    hmap = {r["hour"]: r["n"] for r in hourly}
    c, d2 = st.columns(2)
    with c:
        card("Leave requests per week", "Last 8 weeks", bars([("This week" if w == 0 else f"{w} wk ago", wk.get(w, 0), BLUE) for w in range(7, -1, -1)]))
        card("Leave decision time", "How fast the office decides (paper process: about 2 days)",
             bars([(lab, sum(lo <= h < hi for h in hrs), GREEN if hi <= 6 else AMBER if hi <= 24 else RED) for lab, lo, hi in buckets]))
    with d2:
        card("Laundry demand by hour", "Bookings over the last 30 days: evening peak shows where to add machines",
             bars([(f"{h:02d}:00", hmap.get(h, 0), ACC if hmap.get(h, 0) == max(hmap.values() or [0]) else "#8b5cf6") for h in HOURS]))
    card("Submission rate by assignment", "Share of students who submitted",
         bars([(x["title"] if len(x["title"]) <= 20 else x["title"][:19] + "…", sum(s["assignment_id"] == x["id"] for s in subs) / len(STUDENTS) * 100, BLUE) for x in assigns], maxv=100, fmt=lambda v: f"{v:.0f}%"))

    st.markdown("### ROI estimate")
    st.markdown("<span class='hint'>Adjust the assumptions. Defaults: about 1,400 students (per the institute website); other inputs are illustrative estimates, not measured data.</span>", unsafe_allow_html=True)
    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        students = c1.number_input("Students", 100, 5000, 1400, 50, help="IIM Bodh Gaya lists 1400+ students on its website")
        leaves_m = c2.number_input("Leave requests per month", 0, 5000, 350, 10)
        min_leave = c3.number_input("Minutes saved per leave request", 0, 240, 45, 5)
        queries = c1.number_input("Schedule/venue queries per student per month", 0, 60, 6, 1)
        min_q = c2.number_input("Minutes saved per query", 0, 30, 3, 1)
        cost_hr = c3.number_input("Value of an hour (₹)", 0, 5000, 400, 50)
        build = c1.number_input("Build cost (₹ lakh, one time)", 0.0, 100.0, 8.0, 0.5)
        run_cost = c2.number_input("Running cost (₹ lakh per year)", 0.0, 50.0, 3.0, 0.5)
    hours = 12 * (leaves_m * min_leave + students * queries * min_q) / 60
    benefit = hours * cost_hr / 1e5; net = benefit - run_cost
    kpis([("Hours saved per year", f"{hours:,.0f}", "⧗", BLUE), ("Annual benefit", f"₹{benefit:.1f} lakh", "₹", GREEN, True),
          ("Net of running cost", f"₹{net:.1f} lakh", "＋", ACC), ("Payback", f"{build / net * 12:.1f} months" if net > 0 else "Not recovered", "↻", AMBER)])


def page_governance():
    header("Governance", "Privacy · security · roles")
    yes, no = badge("Yes", "green"), badge("No", "grey")
    card("Who can do what", "Role-based access control", table(["Action", "Student", "Professor", "PGP Office"], [
        ["View timetable, menu", yes, yes, yes],
        ["Submit assignment", badge("Own only", "blue"), no, no],
        ["Post assignment, comment", no, badge("Own courses", "blue"), no],
        ["See leave reason", badge("Own only", "blue"), no, yes],
        ["Approve leave", no, no, yes],
        ["Apply to company", yes, no, no],
        ["Update placement stage", no, no, yes],
        ["Open restricted ID details", badge("Own only", "blue"), no, badge("Purpose, 60 s, logged", "amber")]]))
    a, b = st.columns(2)
    with a:
        card("DPDP Act 2023 mapping", "How CampusOne applies each principle", table(["Principle", "In CampusOne"], [
            ["Data fiduciary", "The institute decides why and how data is processed and stays accountable"],
            ["Purpose limitation", "Restricted ID details open only with a recorded purpose"],
            ["Data minimisation", "ID card shows name, programme and a masked roll number only"],
            ["Transparency", "Students see every access to their data"],
            ["Retention", "Laundry bookings expire; leave records deleted after 1 year"],
            ["Breach readiness", "72-hour notification plan; access logs support investigation"],
            ["Processors", "Cloud host bound by a data processing agreement"]]))
    with b:
        card("Security: CIA triad", "Confidentiality, integrity, availability", table(["", "Control"], [
            [badge("Confidentiality", "blue"), "Role-based access, masked ID, purpose-bound access"],
            [badge("Integrity", "amber"), "One record per slot or application; audit log of decisions"],
            [badge("Availability", "green"), "Cloud hosting, backups, paper process kept as fallback"]]))
        card("Prototype → production", "What changes for a real rollout", table(["Prototype", "Production"], [
            ["Role picker", "Institute single sign-on, server-side access rules"],
            ["Simulated data", "ERP and Moodle LMS integration through APIs (students, courses, assignments)"],
            ["SQLite file", "Managed cloud database with backups and encryption"],
            ["Web app", "Notifications, mobile wrapper, accessibility testing"]]))
    card("Alternatives considered", "Why we chose to build", table(["Option", "Pros", "Cons"], [
        ["Extend existing tools (Moodle LMS, Google Forms, WhatsApp)", "Already in use, familiar", "Still siloed; no shared data, access control or KPIs across tools"],
        ["Buy a campus ERP module", "Proven, supported", "Costly, slow to customise, weak student experience"],
        [badge("Build CampusOne (chosen)", "green"), "Fits our workflows, one shared core, privacy by design", "Needs maintenance and an adoption plan"]]))


# ================================================================= navigation
PAGES = [("team", "Project and team", ":material/info:", page_project),
         ("problem", "Problem and journey", ":material/route:", page_problem),
         ("app", "Live app", ":material/smartphone:", page_app),
         ("arch", "Architecture", ":material/account_tree:", page_architecture),
         ("kpi", "KPIs and ROI", ":material/monitoring:", page_kpis),
         ("gov", "Governance", ":material/shield:", page_governance)]
keys = [p[0] for p in PAGES]
if "page" not in st.session_state:
    st.session_state.page = st.query_params.get("tab", "team") if st.query_params.get("tab", "team") in keys else "team"

with st.sidebar:
    st.markdown('<div class="brand"><div class="lg"></div><div><b>CampusOne</b><small>DTET group project · Group 8</small></div></div>', unsafe_allow_html=True)
    for k, label, icon, _ in PAGES:
        if st.button(label, icon=icon, key=f"nav_{k}", type="primary" if st.session_state.page == k else "tertiary", width="stretch"):
            st.session_state.page = k; st.query_params["tab"] = k; st.rerun()
    st.write("")
    st.segmented_control("Theme", ["Black glass", "White"], key="theme", label_visibility="collapsed")
    st.markdown(f"<div class='hint' style='margin-top:10px'>IIM Bodh Gaya · Term V<br>Data: simulated term, resets on restart</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='qr'><img src='data:image/svg+xml;base64,{QR_SVG}' alt='QR code for the app'>"
                "<div><b>Open on your phone</b><span>Scan with the camera or Google Lens</span></div></div>", unsafe_allow_html=True)

ANIM_CSS = """<style>
@keyframes cnt{from{--num:0}}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes grow{from{width:0}}
@keyframes pop{from{opacity:0;transform:scale(.96)}to{opacity:1;transform:none}}
.cnt{animation:cnt 1.6s cubic-bezier(.16,1,.3,1)}
.hero{animation:pop .7s cubic-bezier(.16,1,.3,1) both}
.ptitle{animation:rise .5s ease-out both}
.kpi{animation:rise .6s cubic-bezier(.16,1,.3,1) both}
.kpi:nth-child(2){animation-delay:.08s}.kpi:nth-child(3){animation-delay:.16s}.kpi:nth-child(4){animation-delay:.24s}
.card{animation:rise .7s cubic-bezier(.16,1,.3,1) .15s both}
.mini{animation:rise .6s ease-out both}.mini:nth-child(2){animation-delay:.12s}.mini:nth-child(3){animation-delay:.24s}.mini:nth-child(4){animation-delay:.36s}
.mem{animation:rise .5s ease-out both}
.mem:nth-child(2){animation-delay:.05s}.mem:nth-child(3){animation-delay:.1s}.mem:nth-child(4){animation-delay:.15s}.mem:nth-child(5){animation-delay:.2s}
.mem:nth-child(6){animation-delay:.25s}.mem:nth-child(7){animation-delay:.3s}.mem:nth-child(8){animation-delay:.35s}.mem:nth-child(9){animation-delay:.4s}.mem:nth-child(10){animation-delay:.45s}
.bars .tr i{animation:grow 1.3s cubic-bezier(.16,1,.3,1) .2s both}
.idc{animation:pop .6s ease-out both}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""
seen = st.session_state.setdefault("animated", set())
if st.session_state.page not in seen:
    st.markdown(ANIM_CSS, unsafe_allow_html=True)
    seen.add(st.session_state.page)
dict((p[0], p[3]) for p in PAGES)[st.session_state.page]()
