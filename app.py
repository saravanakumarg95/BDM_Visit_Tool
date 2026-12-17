import random, sqlite3, datetime as dt
import pandas as pd
import streamlit as st
from clean import load
from rank import rank_outlets, reason

CHECKLISTS = {  # proposed: the brief does not supply these
    "General Trade": ["Stock of fast-moving models checked", "Sales vs last month discussed", "Current scheme explained", "Dues discussed"],
    "Mobile Specialist": ["Model-wise stock gaps checked", "Sales vs last month discussed", "Finance / EMI offers working", "Demo unit on display", "Dues discussed"],
    "Premium Reseller": ["Display meets norms", "Demo units working", "Sales vs last month discussed", "Staff know new offers", "Dues discussed"],
    "Multi-Yard": ["Stock across counters checked", "Sales vs last month discussed", "Display meets norms", "Bulk order plan agreed", "Dues discussed"],
}

st.set_page_config(page_title="Beat", page_icon="📍")
data = st.cache_data(load)
o, b, v, d = data()

db = sqlite3.connect("visits.db")
db.execute("""CREATE TABLE IF NOT EXISTS visits(saved_at TEXT, bdm TEXT, outlet TEXT, outcome TEXT,
 checklist TEXT, blocker TEXT, help TEXT, collected REAL, order_units INTEGER, verified INTEGER)""")
saved = pd.read_sql("SELECT * FROM visits", db)

view = st.sidebar.radio("View", ["My visits", "Manager"])

if view == "Manager":
    st.header("Visits recorded in this app")
    if saved.empty:
        st.info("No visits yet. Save one from My visits.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Visits", len(saved))
        c2.metric("Owner-confirmed", int(saved["verified"].sum()))
        c3.metric("Collected ₹", f"{saved['collected'].sum():,.0f}")
        st.dataframe(saved, hide_index=True)
    st.stop()

name = st.sidebar.selectbox("I am", d["Name"])
me = d[d["Name"] == name].iloc[0]
ranked, p = rank_outlets(o, b, v, me["Territory"])
info = o.set_index("Outlet Code")

st.header(f"{me['Territory']}: who to see next")
done = saved.loc[(saved["bdm"] == me["BDM Code"]) & saved["saved_at"].str.startswith(dt.date.today().isoformat()), "outlet"]
todo = ranked.drop(index=done, errors="ignore")
search = st.text_input("Find any outlet by name or code")
if search:
    t = info[info["Town"] == me["Territory"]]
    hit = t["Outlet Name"].str.contains(search, case=False, regex=False) | t.index.str.contains(search.upper(), regex=False)
    options = list(t[hit].index)
else:
    options = list(todo.head(8).index)
if not options:
    st.info("No matching outlet. Try another name or code.")
    st.stop()

code = st.radio("Choose an outlet", options, format_func=lambda c: f"{info.at[c, 'Outlet Name']} ({c})")
row = info.loc[code]
st.subheader(f"{row['Outlet Name']}, {row['Type']}")
st.write(f"Owner: {row['Owner Name']}")
if code in ranked.index:
    r = ranked.loc[code]
    st.caption(reason(r))
    a, c = st.columns(2)
    a.metric("Latest month", f"₹{r['now']:,.0f}", f"{r['now'] - r['prev']:,.0f} vs previous")
    c.metric("6-month average", f"₹{r['avg']:,.0f}")
    st.bar_chart(p.loc[code])
else:
    st.warning("No billing in the last six months. Ask what stopped them.")

k = f"{me['BDM Code']}-{code}"  # keeps answers from leaking between outlets
outcome = st.radio("What happened?", ["Met the owner", "Owner not available", "Shop closed"], key=k + "o")
answers, blocker, help_, collected, units, verified = {}, "", "", 0.0, 0, False
if outcome == "Met the owner":
    for item in CHECKLISTS[row["Type"]]:
        answers[item] = st.radio(item, ["Yes", "No"], index=None, horizontal=True, key=k + item)
    blocker = st.selectbox("What is holding them back?", ["Nothing", "Margin", "Stock", "Credit", "Low demand", "Display", "Other"], key=k + "b")
    help_ = st.text_input("What will we do to help?", key=k + "h")
    collected = st.number_input("Amount collected (₹)", min_value=0.0, step=1000.0, key=k + "c")
    units = st.number_input("Next order (units)", min_value=0, key=k + "u")
    if row["Phone"]:
        if st.button("Send code to owner"):
            st.session_state[k + "otp"] = str(random.randint(1000, 9999))
        otp = st.session_state.get(k + "otp")
        if otp:
            st.info(f"Demo only, no SMS is sent. Code for number ending {row['Phone'][-4:]}: {otp}")
            entered = st.text_input("Code the owner reads out", key=k + "e")
            verified = entered == otp
            if verified:
                st.success("Owner confirmed")
    else:
        st.warning("No usable phone number. This visit will be saved as unconfirmed.")

if st.button("Save visit", type="primary"):
    if None in answers.values():
        st.error("Answer every checklist item, then save.")
    else:
        text = "; ".join(f"{q}: {a}" for q, a in answers.items())
        with db:
            db.execute("INSERT INTO visits VALUES (?,?,?,?,?,?,?,?,?,?)",
                       (dt.datetime.now().isoformat(timespec="seconds"), me["BDM Code"], code, outcome,
                        text, blocker, help_, collected, int(units), int(verified)))
        st.success("Visit saved" + ("" if verified else " as unconfirmed"))
