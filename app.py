import json
import random
import re
import string
from datetime import datetime
from html import escape as esc
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------- Setup ----------
DB = Path("Library.json")
st.set_page_config(page_title="Library Management System", page_icon="📚", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&family=DM+Sans:wght@400;500;700&display=swap');
:root{--ink:#14213D;--amber:#F2A541;--green:#1F9D7A;--rose:#D1495B;--mist:#F3F5F9;--line:#E2E7F0;}
html, body, [class*="css"], .stApp{font-family:'DM Sans',sans-serif;}
#MainMenu, footer, header{visibility:hidden;}
.block-container{padding-top:1.5rem;max-width:1150px;}

/* Sidebar */
[data-testid="stSidebar"]{background:var(--ink);}
[data-testid="stSidebar"] *{color:#E8ECF5 !important;}
[data-testid="stSidebar"] .stRadio label{padding:.55rem .8rem;border-radius:10px;transition:background .15s;}
[data-testid="stSidebar"] .stRadio label:hover{background:rgba(255,255,255,.08);}
.side-brand{font-family:'Fraunces',serif;font-size:1.5rem;color:#fff;margin-bottom:.2rem;}
.side-sub{font-size:.85rem;opacity:.7;margin-bottom:1rem;}

/* Hero */
.hero{background:linear-gradient(120deg,#14213D 0%,#24407A 100%);border-radius:18px;padding:1.6rem 2rem;margin-bottom:1.4rem;color:#fff;border-bottom:5px solid var(--amber);}
.hero h1{font-family:'Fraunces',serif;font-size:2.1rem;margin:0;color:#fff;}
.hero p{margin:.3rem 0 0;color:#C9D3EA;font-size:1rem;}

/* Stat cards */
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin-bottom:1.4rem;}
.stat{background:#fff;border:1px solid var(--line);border-radius:14px;padding:1rem 1.2rem;border-left:6px solid var(--amber);}
.stat.g{border-left-color:var(--green);} .stat.r{border-left-color:var(--rose);} .stat.b{border-left-color:var(--ink);}
.stat .n{font-family:'Fraunces',serif;font-size:2.1rem;line-height:1;color:var(--ink);}
.stat .l{font-size:.9rem;color:#5B6785;margin-top:.35rem;}

/* Book cards */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;margin-top:.8rem;}
.book{display:flex;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;transition:transform .15s, box-shadow .15s;}
.book:hover{transform:translateY(-3px);box-shadow:0 8px 20px rgba(20,33,61,.12);}
.spine{width:12px;background:linear-gradient(180deg,var(--amber),#E07A5F);}
.b-body{padding:.9rem 1rem;flex:1;}
.b-id{font-size:.75rem;color:#7A86A3;}
.b-title{font-family:'Fraunces',serif;font-size:1.15rem;margin:.15rem 0;color:var(--ink);}
.b-author{font-size:.9rem;color:#5B6785;margin-bottom:.7rem;}
.bar{height:6px;background:var(--line);border-radius:6px;overflow:hidden;margin-bottom:.6rem;}
.bar span{display:block;height:100%;background:var(--green);}
.badge{font-size:.78rem;padding:.2rem .6rem;border-radius:20px;font-weight:700;}
.badge.ok{background:#DDF4EC;color:#14735A;} .badge.out{background:#FBE1E5;color:#A32B3C;}

/* Borrow bars */
.panel{background:#fff;border:1px solid var(--line);border-radius:14px;padding:.6rem 1.2rem;margin-bottom:1rem;}
.row{display:grid;grid-template-columns:minmax(120px,1.2fr) 3fr minmax(110px,1fr);gap:14px;align-items:center;padding:.6rem 0;border-bottom:1px solid var(--line);}
.row:last-child{border-bottom:none;}
.rt{font-weight:700;color:var(--ink);}
.rbar{height:10px;background:var(--line);border-radius:10px;overflow:hidden;}
.rbar span{display:block;height:100%;background:var(--amber);}
.rn{font-size:.85rem;color:#5B6785;text-align:right;}

/* Buttons */
.stButton>button, .stFormSubmitButton>button{background:var(--ink);color:#fff;border:none;border-radius:10px;padding:.55rem 1.4rem;font-weight:700;transition:all .15s;}
.stButton>button:hover, .stFormSubmitButton>button:hover{background:var(--amber);color:var(--ink);}
[data-testid="stForm"]{background:#fff;border:1px solid var(--line);border-radius:16px;padding:1.2rem;}
h2, h3{font-family:'Fraunces',serif;color:var(--ink);}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------- Data helpers ----------
def load():
    if DB.exists():
        try:
            text = DB.read_text().strip()
            if text:
                d = json.loads(text)
                d.setdefault("book", [])
                d.setdefault("members", [])
                return d
        except json.JSONDecodeError:
            pass
    return {"book": [], "members": []}


def save(d):
    DB.write_text(json.dumps(d, indent=4, default=str))


def new_id(prefix, used):
    while True:
        i = prefix + "-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
        if i not in used:
            return i


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def hero(title, sub):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{sub}</p></div>', unsafe_allow_html=True)


def book_card(b):
    total, avail = b.get("copies", 0), b.get("available_copies", 0)
    pct = int(avail / total * 100) if total else 0
    cls = "ok" if avail > 0 else "out"
    label = f"{avail} of {total} available" if avail > 0 else "All copies borrowed"
    return (
        f'<div class="book"><div class="spine"></div><div class="b-body">'
        f'<div class="b-id">{esc(b["id"])}</div>'
        f'<div class="b-title">{esc(b["title"])}</div>'
        f'<div class="b-author">by {esc(b.get("Author_name", "Unknown"))}</div>'
        f'<div class="bar"><span style="width:{pct}%"></span></div>'
        f'<span class="badge {cls}">{label}</span></div></div>'
    )


def flash(msg):
    st.session_state["flash"] = msg


def show_flash():
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))


data = load()
books, members = data["book"], data["members"]

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown('<div class="side-brand">📚 Library</div><div class="side-sub">Manage books and members</div>', unsafe_allow_html=True)
    page = st.radio(
        "Menu",
        ["🏠 Dashboard", "📖 Books", "👥 Members", "📤 Borrow a book", "📥 Return a book"],
        label_visibility="collapsed",
    )

# ---------- Pages ----------
if page == "🏠 Dashboard":
    hero("Welcome back", "Your library at a glance.")
    total_copies = sum(b["copies"] for b in books)
    available = sum(b["available_copies"] for b in books)
    st.markdown(
        f"""<div class="stats">
        <div class="stat b"><div class="n">{len(books)}</div><div class="l">Book titles</div></div>
        <div class="stat g"><div class="n">{available}</div><div class="l">Copies available</div></div>
        <div class="stat r"><div class="n">{total_copies - available}</div><div class="l">Copies borrowed</div></div>
        <div class="stat"><div class="n">{len(members)}</div><div class="l">Members</div></div></div>""",
        unsafe_allow_html=True,
    )
    if books:
        st.subheader("Borrowed copies per book")
        rows = ""
        for b in books:
            out = b["copies"] - b["available_copies"]
            pct = int(out / b["copies"] * 100) if b["copies"] else 0
            rows += (
                f'<div class="row"><div class="rt">{esc(b["title"])}</div>'
                f'<div class="rbar"><span style="width:{pct}%"></span></div>'
                f'<div class="rn">{out} of {b["copies"]} borrowed</div></div>'
            )
        st.markdown(f'<div class="panel">{rows}</div>', unsafe_allow_html=True)
        st.subheader("Recently added")
        recent = sorted(books, key=lambda x: x.get("added_on", ""), reverse=True)[:6]
        st.markdown('<div class="grid">' + "".join(book_card(b) for b in recent) + "</div>", unsafe_allow_html=True)
    else:
        st.info("No books yet. Open **Books** in the menu to add your first one.")

elif page == "📖 Books":
    hero("Books", "Add new books and search your collection.")
    with st.form("add_book", clear_on_submit=True):
        st.subheader("Add a book")
        c1, c2, c3 = st.columns([3, 3, 1])
        title = c1.text_input("Title")
        author = c2.text_input("Author")
        copies = c3.number_input("Copies", min_value=1, value=1, step=1)
        if st.form_submit_button("Add book"):
            if not title.strip() or not author.strip():
                st.error("Please enter both the title and the author.")
            else:
                book = {
                    "id": new_id("B", {b["id"] for b in books}),
                    "title": title.strip(),
                    "Author_name": author.strip(),
                    "copies": int(copies),
                    "available_copies": int(copies),
                    "added_on": now(),
                }
                books.append(book)
                save(data)
                st.success(f"Added “{book['title']}” with ID {book['id']}.")

    st.subheader("All books")
    q = st.text_input("Search by title, author or ID", placeholder="Type to search…")
    only_avail = st.toggle("Show only available books")
    shown = [
        b for b in books
        if q.lower() in f"{b['title']} {b.get('Author_name', '')} {b['id']}".lower()
        and (not only_avail or b["available_copies"] > 0)
    ]
    if shown:
        st.markdown('<div class="grid">' + "".join(book_card(b) for b in shown) + "</div>", unsafe_allow_html=True)
    else:
        st.info("No books match. Try a different search or add a book above.")

elif page == "👥 Members":
    hero("Members", "Register readers and see what they have borrowed.")
    with st.form("add_member", clear_on_submit=True):
        st.subheader("Add a member")
        c1, c2, c3 = st.columns([3, 1, 3])
        name = c1.text_input("Full name")
        age = c2.number_input("Age", min_value=3, max_value=120, value=18, step=1)
        email = c3.text_input("Email")
        if st.form_submit_button("Add member"):
            if not name.strip():
                st.error("Please enter the member's name.")
            elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
                st.error("Please enter a valid email, like name@example.com.")
            else:
                m = {
                    "user_id": new_id("M", {x["user_id"] for x in members}),
                    "name": name.strip(),
                    "age": int(age),
                    "email": email.strip(),
                    "Borrowed": [],
                }
                members.append(m)
                save(data)
                st.success(f"Welcome, {m['name']}! Their member ID is {m['user_id']}.")

    st.subheader("All members")
    if not members:
        st.info("No members yet. Add the first one above.")
    for m in members:
        count = len(m["Borrowed"])
        with st.expander(f"👤 {m['name']}  ·  {m['user_id']}  ·  {count} borrowed"):
            st.write(f"**Email:** {m['email']}   |   **Age:** {m['age']}")
            if m["Borrowed"]:
                st.dataframe(
                    pd.DataFrame(m["Borrowed"]).rename(columns={"book_id": "Book ID", "title": "Title", "borrow_on": "Borrowed on"}),
                    hide_index=True, use_container_width=True,
                )
            else:
                st.caption("No books borrowed right now.")

elif page == "📤 Borrow a book":
    hero("Borrow a book", "Pick a member and an available book.")
    show_flash()
    available_books = [b for b in books if b["available_copies"] > 0]
    if not members or not available_books:
        st.info("You need at least one member and one available book. Add them from the menu.")
    else:
        mem_by_id = {m["user_id"]: m for m in members}
        book_by_id = {b["id"]: b for b in available_books}
        with st.form("borrow"):
            mid = st.selectbox("Member", list(mem_by_id), format_func=lambda i: f"{mem_by_id[i]['name']} ({i})")
            bid = st.selectbox("Book", list(book_by_id), format_func=lambda i: f"{book_by_id[i]['title']} - {book_by_id[i]['available_copies']} left ({i})")
            submit = st.form_submit_button("Borrow book")
        if submit:
            member, book = mem_by_id[mid], book_by_id[bid]
            if any(x["book_id"] == bid for x in member["Borrowed"]):
                st.warning(f"{member['name']} already has this book.")
            else:
                member["Borrowed"].append({"book_id": bid, "title": book["title"], "borrow_on": now()})
                book["available_copies"] -= 1
                save(data)
                flash(f"{member['name']} borrowed “{book['title']}”.")
                st.rerun()

elif page == "📥 Return a book":
    hero("Return a book", "Choose a member, then the book they are returning.")
    show_flash()
    with_books = {m["user_id"]: m for m in members if m["Borrowed"]}
    if not with_books:
        st.info("No one has borrowed a book right now.")
    else:
        mid = st.selectbox("Member", list(with_books), format_func=lambda i: f"{with_books[i]['name']} ({i}) - {len(with_books[i]['Borrowed'])} borrowed")
        member = with_books[mid]
        idx = st.selectbox(
            "Book to return",
            list(range(len(member["Borrowed"]))),
            format_func=lambda k: f"{member['Borrowed'][k]['title']} ({member['Borrowed'][k]['book_id']}) - since {member['Borrowed'][k]['borrow_on']}",
            key=f"ret_{mid}",
        )
        if st.button("Return book"):
            entry = member["Borrowed"].pop(idx)
            for b in books:
                if b["id"] == entry["book_id"]:
                    b["available_copies"] = min(b["copies"], b["available_copies"] + 1)
            save(data)
            flash(f"“{entry['title']}” was returned by {member['name']}.")
            st.rerun()