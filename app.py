"""CampusOne: one app for campus life.

DTET group project (Group 8), IIM Bodh Gaya, Term V.
A Streamlit prototype with a project showcase, a live multi-role app
(Student, Professor, PGP Office), architecture diagrams, KPIs/ROI and governance.

All people in the live app, classes, menus and companies are sample data.
"""
import sqlite3
import datetime as dt
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

st.set_page_config(page_title="CampusOne", page_icon=":material/school:", layout="wide")

IST = ZoneInfo("Asia/Kolkata")
def now(): return dt.datetime.now(IST)
def today(): return now().date()
def ts(): return now().isoformat(timespec="seconds")

# ----------------------------------------------------------------- style
st.markdown("""
<style>
.hero{background:#0b1f4b;color:#fff;border-radius:16px;padding:26px 28px;margin-bottom:18px}
.hero h1{color:#fff;margin:0 0 6px;font-size:2.3rem}
.hero h1 span{color:#ff6aa3}
.hero p{color:#d4dcf0;font-size:1.08rem;margin:0 0 12px}
.pill{display:inline-block;background:#e0115f;color:#fff;border-radius:99px;padding:3px 12px;margin:4px 6px 0 0;font-size:.9rem}
.pill.soft{background:#22397a}
.status{display:inline-block;border:1px solid #9fb0d4;color:#d4dcf0;border-radius:99px;padding:2px 10px;font-size:.85rem;margin-bottom:10px}
.member{border:1px solid #dde3ef;border-radius:12px;padding:12px;text-align:center;margin-bottom:12px}
.member .av{width:46px;height:46px;border-radius:50%;background:#0b1f4b;color:#fff;display:flex;align-items:center;justify-content:center;margin:0 auto 6px;font-weight:700}
.member b{display:block}
.member small{color:#5a6b8c}
.idcard{background:#0b1f4b;color:#fff;border-radius:18px;padding:20px;display:flex;gap:16px;align-items:center;max-width:460px}
.idcard .ph{width:80px;height:100px;border-radius:12px;background:#e8edf8;color:#0b1f4b;display:flex;align-items:center;justify-content:center;font-size:1.8rem;font-weight:700}
.idcard small{color:#c9d4ee}
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------- sample reference data
TEAM = [("Saurav Kumar", "MBA/4059/11"), ("Adhithya K A", "MBA/2005/11"), ("Krishnan M U", "MBA/4037/11"),
        ("Musunuru Varsha", "MBA/1044/11"), ("Abhinav Karela", "MBA/3001/11"), ("Kushal Ghosh", "MBA/4039/11"),
        ("Sougata Hemram", "MBA/2078/11"), ("Abhinav Verma", "MBA/3002/11"), ("Chetan Kumar Kawadeti", "MBA/2024/11"),
        ("Akash Kumar", "MBA/3005/11")]

STUDENTS = {
    "s1": dict(name="Aarav Mehta", prog="PGP 2025-27 · Sec A", roll="PGP/25/017", dob="14 Mar 2001", blood="B+",
               phone="+91 98xxx 41207", emergency="Father · +91 94xxx 10233", room="Hostel B · 214"),
    "s2": dict(name="Diya Nair", prog="PGP 2025-27 · Sec A", roll="PGP/25/042", dob="02 Sep 2000", blood="O+",
               phone="+91 97xxx 55810", emergency="Mother · +91 99xxx 73021", room="Hostel G · 108"),
    "s3": dict(name="Kabir Singh", prog="PGP 2025-27 · Sec B", roll="PGP/25/088", dob="21 Jan 2002", blood="A-",
               phone="+91 90xxx 12698", emergency="Brother · +91 88xxx 40417", room="Hostel B · 305"),
}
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
    d = lambda n: (today() + dt.timedelta(days=n)).isoformat()
    t = lambda h: (now() - dt.timedelta(hours=h)).isoformat(timespec="seconds")
    con.executemany("INSERT INTO assignments(course,title,due,descr,prof,posted) VALUES(?,?,?,?,?,?)", [
        ("Digital Transformation & ET", "Platform strategy memo", d(3), "Two pages on how a campus app could reach critical mass.", PROF, t(48)),
        ("Platform Strategy", "Metcalfe numericals set", d(6), "Solve problems 1 to 5 and show working.", PROF, t(24))])
    con.execute("INSERT INTO submissions VALUES(1,'s2','Memo uploaded to Drive, link shared with the class.',?,'')", (t(2),))
    con.executemany("INSERT INTO leaves(student,from_d,to_d,type,reason,status,remark,applied,decided) VALUES(?,?,?,?,?,?,?,?,?)", [
        ("s3", d(1), d(2), "Family", "Sister's wedding in Patna.", "pending", "", t(5), None),
        ("s2", d(-6), d(-5), "Medical", "Fever, doctor advised rest.", "approved", "Get well soon", t(200), t(197))])
    con.execute("INSERT INTO laundry VALUES(?,19,1,'s2',?)", (d(0), t(1)))
    con.executemany("INSERT INTO companies(name,role,ctc,loc,elig,deadline,ppt,test,intv) VALUES(?,?,?,?,?,?,?,?,?)", [
        ("Northwind Consulting", "Business analyst", 18, "Gurugram", "CGPA 6.5+, no active backlogs", d(2), d(4), d(5), d(7)),
        ("Kosi Fintech", "Product manager", 22, "Bengaluru", "Finance or analytics electives", d(-3), d(-5), d(-1), d(1)),
        ("Bodhi Retail Analytics", "Category manager", 15.5, "Mumbai", "All PGP students", d(5), d(6), d(8), d(10))])
    con.executemany("INSERT INTO applications VALUES(?,?,?,?)", [
        (2, "s2", "interview", t(120)), (2, "s3", "offer", t(140)), (1, "s2", "applied", t(1))])
    con.execute("INSERT INTO id_access_log(student,purpose,by_whom,at) VALUES('s1','Hostel or security check','PGP Office',?)", (t(72),))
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

# ================================================================= PAGES
def page_project():
    st.markdown("""
    <div class="hero">
      <span class="status">Prototype live · 3 roles · 6 modules</span>
      <h1>Campus<span>One</span></h1>
      <p>One app for campus life. Students, professors and the PGP office share one platform for classes,
      assignments, leave, laundry, placements and a privacy-first digital ID, instead of scattered WhatsApp
      groups, emails, paper forms and notice boards.</p>
      <span class="pill">Digital Transformation &amp; Emerging Technology</span>
      <span class="pill">MBA group project · Group 8</span>
      <span class="pill soft">Track 1: vibe-coded campus app</span>
      <span class="pill soft">Leave decision: days → hours</span>
    </div>""", unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("User roles", "3", help="Student, Professor, PGP Office")
    c2.metric("Modules", "6", help="Today, Assignments, Leave, Laundry, Placements, ID card")
    c3.metric("Channels replaced", "5+", help="WhatsApp groups, email, paper forms, notice boards, spreadsheets")
    c4.metric("Restricted ID access", "Logged", help="Opens only with a purpose. "+"Every access is logged and visible to the student")

    st.subheader("Team")
    st.caption(f"{len(TEAM)} members")
    cols = st.columns(5)
    for i, (name, reg) in enumerate(TEAM):
        cols[i % 5].markdown(f'<div class="member"><div class="av">{initials(name)}</div><b>{name}</b><small>{reg}</small></div>',
                             unsafe_allow_html=True)
    st.info("Use the sidebar: **Live app** to try the prototype as a student, professor or PGP office; "
            "**Architecture** for diagrams; **KPIs and ROI** for the business case.")


def page_problem():
    st.title("Problem and customer journey")
    st.markdown("""
A student's day at IIM Bodh Gaya is spread across disconnected channels:

- **Class schedules and venue changes** arrive on WhatsApp groups and email.
- **Assignments** live in one tool, while professors' feedback comes separately.
- **Leave applications** are paper or email based; students wait days for a decision.
- **Laundry and mess** information sits on notice boards; laundry slots are first-come, first-argued.
- **Placement updates** (companies, deadlines, test and interview dates) are scattered across mails and sheets.

Nobody has one view of the day, and the office has no live data (for example, how long leave approvals take).
This is the *siloed architecture* problem from our enterprise-architecture session.
""")
    st.subheader("Customer journey: applying for leave")
    before = pd.DataFrame([
        ("Find the form", "Ask seniors or the office which form to use", "Confused"),
        ("Fill and sign", "Print, fill, get a signature", "Annoyed"),
        ("Submit", "Walk to the PGP office during working hours", "Frustrated"),
        ("Wait", "No status; follow up by email or visit", "Anxious"),
        ("Decision", "Hear back in about 1 to 3 days", "Relieved or upset")],
        columns=["Stage", "Today (without CampusOne)", "Feeling"])
    after = pd.DataFrame([
        ("Open app", "Leave section in CampusOne", "Easy"),
        ("Fill form", "Dates, type, reason on the phone", "Quick"),
        ("Submit", "Instant, from anywhere", "Confident"),
        ("Track", "Status visible: pending, approved, rejected", "Informed"),
        ("Decision", "Office decides in the app, remark visible", "Satisfied")],
        columns=["Stage", "With CampusOne", "Feeling"])
    c1, c2 = st.columns(2)
    c1.markdown("**Before**"); c1.dataframe(before, hide_index=True, width="stretch")
    c2.markdown("**After**"); c2.dataframe(after, hide_index=True, width="stretch")


# ----------------------------------------------------------------- live app
def student_today(sid):
    wd = today().weekday()
    classes = TIMETABLE[wd]
    n = mins_now()
    nxt = next((c for c in classes if n < hm(c[1])), None)
    if nxt:
        st.success(f"**{'In class now' if n >= hm(nxt[0]) else 'Next class at ' + nxt[0]}:** {nxt[2]}  \nVenue: **{nxt[3]}** · {nxt[4]}")
    else:
        st.info("No more classes today.")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Today's classes**")
        if classes:
            st.dataframe(pd.DataFrame(classes, columns=["Start", "End", "Course", "Venue", "Faculty"]), hide_index=True, width="stretch")
        else:
            st.write("No classes today.")
        st.markdown("**Due soon**")
        mine = {s["assignment_id"] for s in q("SELECT assignment_id FROM submissions WHERE student=?", (sid,))}
        due = [a for a in q("SELECT * FROM assignments ORDER BY due") if a["id"] not in mine and days_to(a["due"]) >= 0][:3]
        for a in due:
            st.write(f"- {a['title']} ({a['course']}) · **{due_text(a['due'])}**")
        if not due: st.write("Nothing pending.")
    with c2:
        st.markdown("**Mess menu**")
        rows = []
        for i, (meal, start, end) in enumerate(MEALS):
            serving = hm(start) <= n < hm(end)
            rows.append((meal, f"{start}–{end}", MENU[wd][i] + ("  ← serving now" if serving else "")))
        st.dataframe(pd.DataFrame(rows, columns=["Meal", "Time", "Menu"]), hide_index=True, width="stretch")
        st.markdown("**My status**")
        ln = q("SELECT * FROM laundry WHERE student=? AND day>=? ORDER BY day,hour LIMIT 1", (sid, today().isoformat()))
        lv = q("SELECT * FROM leaves WHERE student=? ORDER BY id DESC LIMIT 1", (sid,))
        if ln:
            b = ln[0]
            st.write(f"- Laundry: {fmt(b['day'])}, {b['hour']:02d}:00 · machine {b['machine']}")
        else:
            st.write("- Laundry: no booking")
        if lv:
            l = lv[0]
            st.write(f"- Latest leave: {fmt(l['from_d'])}–{fmt(l['to_d'])} · {l['status']}")
        else:
            st.write("- Latest leave: none")
        st.write(f"- Placement: **{placement_status(sid)}**")


def student_assignments(sid):
    for a in q("SELECT * FROM assignments ORDER BY due"):
        sub = q("SELECT * FROM submissions WHERE assignment_id=? AND student=?", (a["id"], sid))
        with st.container(border=True):
            st.markdown(f"**{a['title']}** · {a['course']} · {a['prof']} · *{'Submitted' if sub else due_text(a['due'])}*")
            if a["descr"]: st.caption(a["descr"])
            if sub:
                st.write(f"Your submission: {sub[0]['content']}")
                st.write(f"Professor's comment: {sub[0]['comment']}" if sub[0]["comment"] else "Awaiting feedback.")
            else:
                txt = st.text_area("Your submission (link or note)", key=f"sub{a['id']}")
                if st.button("Submit", key=f"sb{a['id']}", type="primary"):
                    if txt.strip():
                        run("INSERT OR REPLACE INTO submissions VALUES(?,?,?,?,'')", (a["id"], sid, txt.strip(), ts()))
                        st.rerun()
                    else:
                        st.warning("Write something before submitting.")


def student_leave(sid):
    with st.form("leave", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        f = c1.date_input("From", today())
        t = c2.date_input("To", today())
        typ = c3.selectbox("Type", ["Medical", "Family", "Placement / internship", "Personal"])
        reason = st.text_area("Reason (only the PGP office sees this)")
        if st.form_submit_button("Submit application", type="primary"):
            if t < f: st.error("The end date must be on or after the start date.")
            elif not reason.strip(): st.error("Add a short reason.")
            else:
                run("INSERT INTO leaves(student,from_d,to_d,type,reason,status,remark,applied) VALUES(?,?,?,?,?,'pending','',?)",
                    (sid, f.isoformat(), t.isoformat(), typ, reason.strip(), ts()))
                st.success("Sent to the PGP office.")
    rows = q("SELECT from_d,to_d,type,status,remark FROM leaves WHERE student=? ORDER BY id DESC", (sid,))
    st.markdown("**My applications**")
    if rows:
        st.dataframe(pd.DataFrame(rows).rename(columns={"from_d": "From", "to_d": "To", "type": "Type", "status": "Status", "remark": "Office remark"}),
                     hide_index=True, width="stretch")
    else:
        st.write("No applications yet.")


def student_laundry(sid):
    st.caption("Hostel laundry room, 2 machines, 1-hour slots. Fair use: at most 2 upcoming bookings per student.")
    days = [today() + dt.timedelta(days=i) for i in range(7)]
    day = st.radio("Day", days, format_func=lambda d: "Today" if d == today() else d.strftime("%a %d"), horizontal=True)
    booked = {(r["hour"], r["machine"]): r["student"] for r in q("SELECT * FROM laundry WHERE day=?", (day.isoformat(),))}
    upcoming = q("SELECT COUNT(*) c FROM laundry WHERE student=? AND day>=?", (sid, today().isoformat()))[0]["c"]
    hdr = st.columns([1, 2, 2]); hdr[0].markdown("**Time**"); hdr[1].markdown("**Machine 1**"); hdr[2].markdown("**Machine 2**")
    for h in HOURS:
        cols = st.columns([1, 2, 2])
        cols[0].write(f"{h:02d}:00")
        for m in (1, 2):
            who = booked.get((h, m))
            past = day == today() and h <= now().hour
            if who == sid:
                if cols[m].button("Yours · cancel", key=f"l{h}{m}"):
                    run("DELETE FROM laundry WHERE day=? AND hour=? AND machine=?", (day.isoformat(), h, m)); st.rerun()
            elif who or past:
                cols[m].button("Booked" if who else "Closed", key=f"l{h}{m}", disabled=True)
            elif cols[m].button("Free · book", key=f"l{h}{m}", type="primary"):
                if upcoming >= 2:
                    st.toast("Fair-use rule: at most 2 upcoming bookings.")
                else:
                    try:
                        run("INSERT INTO laundry VALUES(?,?,?,?,?)", (day.isoformat(), h, m, sid, ts())); st.rerun()
                    except sqlite3.IntegrityError:
                        st.toast("Someone just booked this slot. Pick another.")


def timeline(c):
    steps = [("Applications close", c["deadline"]), ("Pre-placement talk", c["ppt"]), ("Online test", c["test"]), ("Interviews", c["intv"])]
    return "  \n".join((f"~~{fmt(d)} · {l}~~" if days_to(d) < 0 else f"**{fmt(d)}** · {l}") for l, d in steps if d)


def student_placement(sid):
    status = placement_status(sid)
    mine = {a["company_id"]: a for a in q("SELECT * FROM applications WHERE student=?", (sid,))}
    comps = q("SELECT * FROM companies")
    comps.sort(key=lambda c: (days_to(c["deadline"]) < 0, c["deadline"]))
    c1, c2, c3 = st.columns(3)
    c1.metric("My placement status", status)
    c2.metric("My applications", len(mine))
    c3.metric("Companies open", sum(days_to(c["deadline"]) >= 0 for c in comps))
    for c in comps:
        with st.container(border=True):
            a, b = st.columns([3, 2])
            a.markdown(f"**{c['name']}** · {c['role']} · ₹{c['ctc']:g} LPA · {c['loc']}")
            a.caption(f"Eligibility: {c['elig']}")
            b.markdown(timeline(c))
            if c["id"] in mine:
                a.markdown(f"Stage: **{STAGE_LABEL[mine[c['id']]['stage']]}**")
            elif days_to(c["deadline"]) < 0:
                a.markdown("Applications **closed**")
            elif a.button(f"Apply (closes {fmt(c['deadline'])})", key=f"ap{c['id']}", type="primary"):
                run("INSERT OR IGNORE INTO applications VALUES(?,?,'applied',?)", (c["id"], sid, ts())); st.rerun()


def student_id(sid):
    s = STUDENTS[sid]
    masked = s["roll"][:-3] + "•" + s["roll"][-2:]
    st.markdown(f"""<div class="idcard"><div class="ph">{initials(s['name'])}</div>
      <div><small>Student identity card</small><h3 style="color:#fff;margin:2px 0">{s['name']}</h3>
      <div>{s['prog']}</div><div>Roll {masked}</div><small>Valid till Apr 2027 · verify with the PGP office</small></div></div>""",
                unsafe_allow_html=True)
    st.write("")
    show = st.toggle("Show my restricted details", key=f"own{sid}")
    st.dataframe(pd.DataFrame([(label, s[k] if show else "Restricted") for k, label in PRIVATE], columns=["Field", "Value"]),
                 hide_index=True, width="stretch")
    st.markdown("**Who viewed my details**")
    log = q("SELECT by_whom,purpose,at FROM id_access_log WHERE student=? ORDER BY id DESC", (sid,))
    if log:
        st.dataframe(pd.DataFrame(log).rename(columns={"by_whom": "Who", "purpose": "Purpose", "at": "When"}), hide_index=True, width="stretch")
    else:
        st.write("Nobody has opened your restricted details.")


def prof_today():
    classes = [c for c in TIMETABLE[today().weekday()] if c[4] == PROF]
    st.metric("Your classes today", len(classes))
    if classes:
        st.dataframe(pd.DataFrame(classes, columns=["Start", "End", "Course", "Venue", "Faculty"]), hide_index=True, width="stretch")


def prof_assignments():
    with st.form("post", clear_on_submit=True):
        c1, c2 = st.columns(2)
        course = c1.selectbox("Course", PROF_COURSES)
        due = c2.date_input("Due date", today() + dt.timedelta(days=7))
        title = st.text_input("Title")
        descr = st.text_area("Instructions")
        if st.form_submit_button("Post to students", type="primary"):
            if title.strip():
                run("INSERT INTO assignments(course,title,due,descr,prof,posted) VALUES(?,?,?,?,?,?)",
                    (course, title.strip(), due.isoformat(), descr.strip(), PROF, ts()))
                st.success("Posted. Students see it now.")
            else:
                st.error("Add a title.")
    for a in q("SELECT * FROM assignments WHERE prof=? ORDER BY id DESC", (PROF,)):
        subs = q("SELECT * FROM submissions WHERE assignment_id=?", (a["id"],))
        with st.container(border=True):
            st.markdown(f"**{a['title']}** · {a['course']} · due {fmt(a['due'])} · {len(subs)}/{len(STUDENTS)} submitted")
            st.progress(len(subs) / len(STUDENTS))
            for s in subs:
                st.write(f"**{STUDENTS[s['student']]['name']}:** {s['content']}")
                cm = st.text_input("Comment", value=s["comment"], key=f"cm{a['id']}{s['student']}")
                if st.button("Save comment", key=f"cs{a['id']}{s['student']}"):
                    run("UPDATE submissions SET comment=? WHERE assignment_id=? AND student=?", (cm, a["id"], s["student"]))
                    st.toast("Comment saved.")


def office_leave():
    pend = q("SELECT * FROM leaves WHERE status='pending' ORDER BY id")
    st.markdown(f"**Pending leave ({len(pend)})**")
    for l in pend:
        with st.container(border=True):
            st.markdown(f"**{STUDENTS[l['student']]['name']}** · {l['type']} · {fmt(l['from_d'])} – {fmt(l['to_d'])}")
            st.caption(l["reason"])
            rm = st.text_input("Remark (visible to the student)", key=f"rm{l['id']}")
            c1, c2, _ = st.columns([1, 1, 4])
            for col, label, status in ((c1, "Approve", "approved"), (c2, "Reject", "rejected")):
                if col.button(label, key=f"{status}{l['id']}", type="primary" if status == "approved" else "secondary"):
                    run("UPDATE leaves SET status=?, remark=?, decided=? WHERE id=?", (status, rm, ts(), l["id"])); st.rerun()
    done = q("SELECT student,from_d,to_d,type,status,remark FROM leaves WHERE status!='pending' ORDER BY decided DESC")
    st.markdown("**Decided**")
    if done:
        df = pd.DataFrame(done); df["student"] = df["student"].map(lambda k: STUDENTS[k]["name"])
        st.dataframe(df, hide_index=True, width="stretch")


def office_placements():
    with st.expander("Add a company", expanded=False):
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
    for c in q("SELECT * FROM companies ORDER BY id DESC"):
        apps = q("SELECT * FROM applications WHERE company_id=?", (c["id"],))
        with st.container(border=True):
            st.markdown(f"**{c['name']}** · {c['role']} · ₹{c['ctc']:g} LPA · closes {fmt(c['deadline'])} · {len(apps)} applied")
            for a in apps:
                c1, c2 = st.columns([2, 2])
                c1.write(STUDENTS[a["student"]]["name"])
                new = c2.selectbox("Stage", STAGES, index=STAGES.index(a["stage"]), format_func=STAGE_LABEL.get,
                                   key=f"st{c['id']}{a['student']}", label_visibility="collapsed")
                if new != a["stage"]:
                    run("UPDATE applications SET stage=? WHERE company_id=? AND student=?", (new, c["id"], a["student"])); st.rerun()


def office_id_check():
    st.caption("Restricted details open only with a purpose, are shown for 60 seconds, and every access is logged and shown to the student.")
    c1, c2 = st.columns(2)
    sid = c1.selectbox("Student", list(STUDENTS), format_func=lambda k: STUDENTS[k]["name"])
    purpose = c2.selectbox("Purpose", ["", "Medical emergency", "Hostel or security check", "Exam hall verification", "Placement document check"],
                           format_func=lambda p: p or "Choose a purpose")
    if st.button("Reveal for 60 seconds", type="primary"):
        if not purpose:
            st.error("Choose a purpose first. Access without a purpose is not allowed.")
        else:
            run("INSERT INTO id_access_log(student,purpose,by_whom,at) VALUES(?,?,'PGP Office',?)", (sid, purpose, ts()))
            st.session_state["reveal"] = (sid, now() + dt.timedelta(seconds=60))
    rv = st.session_state.get("reveal")
    if rv and now() < rv[1]:
        s = STUDENTS[rv[0]]
        st.warning(f"Showing restricted details for {s['name']} until {rv[1].strftime('%H:%M:%S')}. This access has been logged.")
        st.dataframe(pd.DataFrame([(label, s[k]) for k, label in PRIVATE], columns=["Field", "Value"]), hide_index=True, width="stretch")
    st.markdown("**Access log**")
    log = q("SELECT student,purpose,by_whom,at FROM id_access_log ORDER BY id DESC LIMIT 20")
    if log:
        df = pd.DataFrame(log); df["student"] = df["student"].map(lambda k: STUDENTS[k]["name"])
        st.dataframe(df, hide_index=True, width="stretch")


def page_app():
    st.title("Live app")
    st.caption("Sample people, classes, menus and companies. In production, institute single sign-on would decide your role; here you pick it.")
    role = st.radio("Sign in as", ["Student", "Professor", "PGP Office"], horizontal=True)
    if role == "Student":
        sid = st.selectbox("Student", list(STUDENTS), format_func=lambda k: f"{STUDENTS[k]['name']} · {STUDENTS[k]['prog']}")
        tabs = st.tabs(["Today", "Assignments", "Placement", "Leave", "Laundry", "ID card"])
        with tabs[0]: student_today(sid)
        with tabs[1]: student_assignments(sid)
        with tabs[2]: student_placement(sid)
        with tabs[3]: student_leave(sid)
        with tabs[4]: student_laundry(sid)
        with tabs[5]: student_id(sid)
    elif role == "Professor":
        st.markdown(f"Signed in as **{PROF}**")
        tabs = st.tabs(["Today", "Assignments"])
        with tabs[0]: prof_today()
        with tabs[1]: prof_assignments()
    else:
        tabs = st.tabs(["Leave approvals", "Placements", "ID check"])
        with tabs[0]: office_leave()
        with tabs[1]: office_placements()
        with tabs[2]: office_id_check()
    if st.button("Refresh to see others' changes"):
        st.rerun()


# ----------------------------------------------------------------- architecture
USE_CASE = """
digraph G { rankdir=LR; node [fontname="Helvetica", fontsize=11];
  Student [shape=box, style="rounded,filled", fillcolor="#0b1f4b", fontcolor=white];
  Professor [shape=box, style="rounded,filled", fillcolor="#0b1f4b", fontcolor=white];
  Office [label="PGP Office", shape=box, style="rounded,filled", fillcolor="#0b1f4b", fontcolor=white];
  subgraph cluster_s { label="CampusOne system"; style=dashed; node [shape=ellipse, style=filled, fillcolor="#EEEDFE"];
    a1[label="View timetable and venue"]; a2[label="View mess menu"]; a3[label="Submit assignment"]; a4[label="Apply for leave"];
    a5[label="Book laundry slot"]; a6[label="View ID card and access log"]; a7[label="Apply to company"]; a8[label="Track placement stage"];
    node [fillcolor="#E1F5EE"];
    b1[label="Post assignment"]; b2[label="Review and comment"];
    c1[label="Approve or reject leave"]; c2[label="Post company and dates"]; c3[label="Update applicant stage"];
    c4[label="Reveal ID with purpose"]; c5[label="View KPI dashboard"];
    sso[label="Sign in via SSO", fillcolor="#FAEEDA"]; logx[label="Log access", fillcolor="#FAEEDA"];
  }
  Student -> {a1 a2 a3 a4 a5 a6 a7 a8} [arrowhead=none];
  {b1 b2} -> Professor [dir=back, arrowtail=none];
  {c1 c2 c3 c4 c5} -> Office [dir=back, arrowtail=none];
  c4 -> logx [style=dashed, label="«include»", fontsize=9];
  a3 -> sso [style=dashed, label="«include»", fontsize=9];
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
  subgraph cluster_c { label="CampusOne"; style="rounded,filled"; fillcolor="#EEEDFE";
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


def page_architecture():
    st.title("Architecture")
    st.markdown("CampusOne replaces siloed channels with **one shared core** (enterprise architecture's *desired result*). "
                "Layers: user interface → module services (microservice-style: timetable, assignments, leave, laundry, placements, ID) "
                "→ database with audit log → cloud hosting, connected to institute systems through APIs.")
    t = st.tabs(["Use case", "ER diagram", "Data flow", "Decision tree"])
    with t[0]: st.graphviz_chart(USE_CASE, width="stretch")
    with t[1]: st.graphviz_chart(ER, width="stretch")
    with t[2]: st.graphviz_chart(DATA_FLOW, width="stretch")
    with t[3]:
        st.graphviz_chart(DECISION, width="stretch")
        st.caption("The prototype enforces everything from 'Restricted data?' down. SSO and role checks are simulated by the role picker.")


# ----------------------------------------------------------------- KPIs and ROI
def page_kpis():
    st.title("KPIs and ROI")
    leaves = q("SELECT * FROM leaves")
    decided = [l for l in leaves if l["decided"]]
    hrs = [(dt.datetime.fromisoformat(l["decided"]) - dt.datetime.fromisoformat(l["applied"])).total_seconds() / 3600 for l in decided]
    assigns = q("SELECT * FROM assignments"); subs = q("SELECT * FROM submissions")
    week = [(today() + dt.timedelta(days=i)).isoformat() for i in range(7)]
    laundry = q(f"SELECT day, COUNT(*) n FROM laundry WHERE day IN ({','.join('?'*7)}) GROUP BY day", week)
    placed = sum(placement_status(s) == "Placed" for s in STUDENTS)

    c = st.columns(4)
    c[0].metric("Pending leave requests", sum(l["status"] == "pending" for l in leaves))
    c[1].metric("Avg leave decision time", f"{sum(hrs)/len(hrs):.0f} h" if hrs else "–", help="Paper process: about 2 days")
    c[2].metric("Assignment submission rate", f"{(len(subs)/(len(assigns)*len(STUDENTS))*100 if assigns else 0):.0f}%")
    c[3].metric("Students placed", f"{placed/len(STUDENTS)*100:.0f}%")
    st.caption("Live numbers from the prototype's sample data. They change as you use the Live app.")

    a, b = st.columns(2)
    with a:
        st.markdown("**Placement funnel**")
        apps = q("SELECT stage FROM applications")
        funnel = pd.DataFrame({"Stage": [STAGE_LABEL[s] for s in STAGES[:4]],
                               "Applications": [sum(1 for x in apps if STAGES.index(x["stage"]) >= i and x["stage"] != "rejected") for i in range(4)]})
        st.bar_chart(funnel, x="Stage", y="Applications", sort=False)
    with b:
        st.markdown("**Laundry bookings, next 7 days**")
        cnt = {r["day"]: r["n"] for r in laundry}
        st.bar_chart(pd.DataFrame({"Day": [dt.date.fromisoformat(d).strftime("%a %d") for d in week], "Bookings": [cnt.get(d, 0) for d in week]}),
                     x="Day", y="Bookings", sort=False)

    st.subheader("ROI estimate")
    st.caption("Adjust the assumptions. Defaults are illustrative estimates for a 600-student programme, not measured data.")
    c1, c2, c3 = st.columns(3)
    students = c1.number_input("Students", 100, 2000, 600, 50)
    leaves_m = c2.number_input("Leave requests per month", 0, 2000, 150, 10)
    min_saved_leave = c3.number_input("Minutes saved per leave request (student + staff)", 0, 240, 45, 5)
    queries = c1.number_input("Schedule/venue queries per student per month", 0, 60, 6, 1)
    min_saved_q = c2.number_input("Minutes saved per query", 0, 30, 3, 1)
    cost_hr = c3.number_input("Value of an hour (₹)", 0, 5000, 400, 50)
    build = c1.number_input("Build cost (₹ lakh, one time)", 0.0, 100.0, 8.0, 0.5)
    run_cost = c2.number_input("Running cost (₹ lakh per year: cloud, support)", 0.0, 50.0, 3.0, 0.5)
    hours_year = 12 * (leaves_m * min_saved_leave + students * queries * min_saved_q) / 60
    benefit = hours_year * cost_hr / 1e5
    net = benefit - run_cost
    r = st.columns(3)
    r[0].metric("Hours saved per year", f"{hours_year:,.0f}")
    r[1].metric("Annual benefit", f"₹{benefit:.1f} lakh")
    r[2].metric("Payback", f"{build/net*12:.1f} months" if net > 0 else "Not recovered")


# ----------------------------------------------------------------- governance
def page_governance():
    st.title("Governance, privacy and security")
    st.subheader("Who can do what (role-based access)")
    st.dataframe(pd.DataFrame([
        ("View timetable, menu", "Yes", "Yes", "Yes"),
        ("Submit assignment", "Own only", "No", "No"),
        ("Post assignment, comment", "No", "Own courses", "No"),
        ("See leave reason", "Own only", "No", "Yes"),
        ("Approve leave", "No", "No", "Yes"),
        ("Apply to company", "Yes", "No", "No"),
        ("Update placement stage", "No", "No", "Yes"),
        ("Open restricted ID details", "Own only", "No", "With purpose, 60 s, logged")],
        columns=["Action", "Student", "Professor", "PGP Office"]), hide_index=True, width="stretch")
    st.subheader("DPDP Act 2023 mapping")
    st.dataframe(pd.DataFrame([
        ("Data fiduciary", "The institute decides why and how student data is processed and stays accountable"),
        ("Purpose limitation", "Restricted ID details open only with a recorded purpose"),
        ("Data minimisation", "ID card shows only name, programme and masked roll number"),
        ("Transparency", "Students see every access to their data ('Who viewed my details')"),
        ("Retention and erasure", "Laundry bookings auto-expire; leave records deleted after 1 year"),
        ("Breach readiness", "72-hour notification plan; access logs support investigation"),
        ("Vendors (processors)", "Cloud host bound by a data processing agreement")],
        columns=["Principle", "How CampusOne applies it"]), hide_index=True, width="stretch")
    st.subheader("Security (CIA triad)")
    st.markdown("- **Confidentiality:** role-based access, masked ID, purpose-bound access.\n"
                "- **Integrity:** one record per slot or application (no double booking), audit log of decisions.\n"
                "- **Availability:** cloud hosting, backups, the paper process kept as a fallback (business continuity).")
    st.subheader("Prototype → production")
    st.markdown("- Role picker → **institute single sign-on** with server-side access rules.\n"
                "- Sample data → **ERP integration** for students, courses and timetable.\n"
                "- SQLite file → **managed cloud database** with backups and encryption.\n"
                "- Add notifications (email, app), mobile app wrapper, and accessibility testing.")
    st.subheader("Alternatives considered")
    st.dataframe(pd.DataFrame([
        ("Extend existing tools (Classroom, Forms, WhatsApp)", "Free, familiar", "Still siloed; no shared data, no access control or KPIs"),
        ("Buy a campus ERP module", "Proven, supported", "Costly, slow to customise, poor student experience"),
        ("Build CampusOne (chosen)", "Fits our workflows, one shared core, privacy by design", "Needs maintenance and adoption effort")],
        columns=["Option", "Pros", "Cons"]), hide_index=True, width="stretch")


# ================================================================= navigation
PAGES = {"Project and team": page_project, "Problem and journey": page_problem, "Live app": page_app,
         "Architecture": page_architecture, "KPIs and ROI": page_kpis, "Governance": page_governance}
with st.sidebar:
    st.markdown("## CampusOne")
    choice = st.radio("Go to", list(PAGES), label_visibility="collapsed")
    st.caption("DTET group project · Group 8 · IIM Bodh Gaya")
PAGES[choice]()
