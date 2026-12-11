import json, os, re, uuid
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Calorie Tracker", page_icon="🥗", layout="centered")

# ---------- Look & feel (colors work in light and dark mode) ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, .stApp, .stMarkdown, .stMarkdown p, label, button p, input { font-family: 'Inter', sans-serif; }
.block-container { max-width: 780px; padding-top: 2.2rem; }
footer { visibility: hidden; }
.hero { position: relative; overflow: hidden; color: #fff; padding: 26px; border-radius: 22px; margin-bottom: 18px;
        background: linear-gradient(135deg, #0f766e 0%, #0369a1 100%); box-shadow: 0 10px 30px rgba(3,105,161,.25); }
.hero:after { content: ""; position: absolute; right: -40px; top: -40px; width: 190px; height: 190px;
              border-radius: 50%; background: rgba(255,255,255,.12); }
.hero-t { font-size: 1.65rem; font-weight: 800; letter-spacing: -.02em; }
.hero-s { opacity: .9; margin-top: 4px; font-size: .95rem; }
.hero-b { display: inline-block; margin-top: 12px; background: rgba(255,255,255,.2); padding: 5px 13px;
          border-radius: 999px; font-size: .82rem; font-weight: 600; }
.stepper { display: flex; align-items: center; margin: 4px 0 14px; }
.dot { width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
       font-weight: 700; font-size: .85rem; background: rgba(128,128,128,.25); flex: none; }
.dot.done { background: #10b981; color: #fff; }
.dot.now { background: #0ea5e9; color: #fff; }
.slabel { font-size: .8rem; font-weight: 600; margin: 0 8px; }
.line { flex: 1; height: 2px; background: rgba(128,128,128,.25); min-width: 12px; }
.line.done { background: #10b981; }
.hint { padding: 11px 15px; border-radius: 12px; background: rgba(14,165,233,.14);
        border: 1px solid rgba(14,165,233,.3); margin: 4px 0 14px; font-size: .92rem; }
.card { background: rgba(128,128,128,.07); border: 1px solid rgba(128,128,128,.2); border-radius: 18px;
        padding: 18px 20px; margin-bottom: 14px; }
.panel { display: flex; gap: 22px; align-items: center; flex-wrap: wrap; justify-content: center; }
.minis { flex: 1; min-width: 210px; display: flex; flex-direction: column; gap: 10px; }
.mini { display: flex; justify-content: space-between; align-items: center; padding: 11px 14px;
        border-radius: 12px; background: rgba(128,128,128,.1); }
.mini .k { font-size: .85rem; opacity: .8; display: flex; align-items: center; gap: 8px; }
.mini .v { font-weight: 800; font-size: 1.15rem; }
.pip { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin: 8px 0 14px; }
.stat { background: rgba(128,128,128,.07); border: 1px solid rgba(128,128,128,.2); padding: 14px 16px;
        border-radius: 16px; }
.stat .lbl { font-size: .72rem; text-transform: uppercase; letter-spacing: .06em; opacity: .75;
             display: flex; align-items: center; gap: 6px; font-weight: 600; }
.stat .val { font-size: 1.7rem; font-weight: 800; line-height: 1.25; margin-top: 4px; }
.stat .sub { font-size: .78rem; opacity: .7; }
.bar { height: 7px; border-radius: 8px; background: rgba(128,128,128,.25); margin-top: 9px; overflow: hidden; }
.bar > div { height: 100%; border-radius: 8px; }
.ringwrap { position: relative; width: 170px; height: 170px; flex: none; }
.ring { width: 100%; height: 100%; border-radius: 50%;
        -webkit-mask: radial-gradient(farthest-side, transparent 74%, #000 75%);
        mask: radial-gradient(farthest-side, transparent 74%, #000 75%); }
.ringtxt { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center;
           justify-content: center; text-align: center; }
.ringtxt .big { font-size: 2.1rem; font-weight: 800; line-height: 1; letter-spacing: -.02em; }
.ringtxt .small { font-size: .74rem; opacity: .7; margin-top: 5px; max-width: 100px; }
.sec { font-size: 1.08rem; font-weight: 700; margin: 24px 0 10px; display: flex; align-items: center; gap: 9px; }
.sec:before { content: ""; width: 5px; height: 19px; border-radius: 4px; background: linear-gradient(#10b981, #0ea5e9); }
.mealhead { font-size: 1.05rem; font-weight: 700; margin: 16px 0 4px; }
.preview { padding: 11px 15px; border-radius: 12px; background: rgba(16,185,129,.14);
           border: 1px solid rgba(16,185,129,.3); margin-bottom: 12px; font-size: .92rem; }
[data-baseweb="tab-list"] { gap: 6px; background: rgba(128,128,128,.1); padding: 5px; border-radius: 999px; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none; }
button[role="tab"] { border-radius: 999px; padding: 8px 14px; height: auto; font-weight: 600; }
button[role="tab"][aria-selected="true"] { background: linear-gradient(135deg, #059669, #0ea5e9); }
button[role="tab"][aria-selected="true"] p { color: #fff; }
.stButton > button, .stFormSubmitButton > button { width: 100%; min-height: 3.1rem; font-size: 1.02rem;
        font-weight: 600; border-radius: 14px; transition: all .15s ease; }
.stButton > button:hover { transform: translateY(-1px); box-shadow: 0 4px 14px rgba(0,0,0,.12); }
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
    background: linear-gradient(135deg, #059669, #0ea5e9); border: none; color: #fff; }
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] { border-radius: 12px; }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 16px; }
</style>
""", unsafe_allow_html=True)

# ---------- Constants ----------
MEALS = {"Breakfast": "🌅", "Lunch": "☀️", "Dinner": "🌙", "Snacks": "🍪"}
ACTIVITY = {
    "Sedentary (desk job, little exercise)": 1.2,
    "Lightly active (exercise 1-3 days/week)": 1.375,
    "Moderately active (exercise 3-5 days/week)": 1.55,
    "Very active (hard exercise 6-7 days/week)": 1.725,
}
GOALS = {
    "Maintain weight": 0,
    "Gradual loss (about 0.5 kg/week)": -500,
    "Gradual gain (about 0.25 kg/week)": 300,
}
MIN_KCAL = {"Male": 1500, "Female": 1200}  # safe minimum intake
WATER_GOAL = 8
GROQ_MODEL = "openai/gpt-oss-20b"  # free Groq model (llama-3.1-8b-instant was retired Aug 2026)
C_PROTEIN, C_CARBS, C_FAT = "#3b82f6", "#f59e0b", "#ec4899"

# name: (portion, grams, kcal, protein g, carbs g, fat g)  -- approximate values
FOODS = {
    "Roti": ("1 medium", 40, 110, 3.5, 22, 1),
    "Roti with ghee": ("1 medium", 45, 140, 3.5, 22, 4),
    "Paratha (plain)": ("1 piece", 80, 260, 5, 33, 12),
    "Aloo paratha": ("1 piece", 120, 300, 6, 40, 12),
    "Puri": ("1 piece", 50, 180, 3, 22, 9),
    "Naan": ("1 piece", 90, 260, 8, 48, 4),
    "Chawal (boiled rice)": ("1 cup", 160, 205, 4, 45, 0.4),
    "Chicken biryani": ("1 plate", 300, 490, 22, 60, 17),
    "Pulao": ("1 plate", 250, 400, 10, 58, 14),
    "Khichdi": ("1 plate", 250, 330, 11, 55, 7),
    "Daal masoor": ("1 bowl", 200, 200, 12, 28, 5),
    "Daal chana": ("1 bowl", 200, 260, 13, 33, 8),
    "Daal mash": ("1 bowl", 200, 230, 12, 28, 8),
    "Chana masala": ("1 bowl", 200, 280, 12, 38, 9),
    "Rajma": ("1 bowl", 200, 230, 12, 35, 4),
    "Chicken salan": ("1 bowl", 200, 300, 24, 8, 19),
    "Chicken karahi": ("1 bowl", 200, 330, 26, 6, 23),
    "Beef salan": ("1 bowl", 200, 380, 25, 8, 28),
    "Mutton karahi": ("1 bowl", 200, 420, 26, 6, 32),
    "Aloo gosht": ("1 bowl", 250, 380, 20, 18, 25),
    "Qeema": ("1 bowl", 200, 400, 27, 6, 30),
    "Nihari": ("1 bowl", 250, 450, 28, 8, 34),
    "Haleem": ("1 bowl", 250, 340, 20, 28, 16),
    "Seekh kabab": ("1 piece", 60, 150, 10, 2, 11),
    "Chapli kabab": ("1 piece", 90, 220, 13, 6, 16),
    "Shami kabab": ("1 piece", 50, 100, 7, 6, 5),
    "Chicken tikka": ("1 piece", 100, 165, 25, 2, 6),
    "Fish fry": ("1 piece", 100, 220, 20, 8, 12),
    "Aloo bhujia": ("1 bowl", 150, 190, 3, 22, 10),
    "Bhindi": ("1 bowl", 150, 140, 3, 12, 9),
    "Palak paneer": ("1 bowl", 200, 290, 12, 10, 22),
    "Mixed sabzi": ("1 bowl", 150, 130, 3, 14, 7),
    "Egg (boiled)": ("1 egg", 50, 78, 6, 0.6, 5),
    "Omelette": ("1 egg", 70, 140, 8, 1, 11),
    "Anda bhurji": ("2 eggs", 120, 220, 13, 4, 17),
    "Dahi (yogurt)": ("1 bowl", 100, 61, 3.5, 4.7, 3.3),
    "Raita": ("1 bowl", 100, 70, 3, 5, 4),
    "Lassi (sweet)": ("1 glass", 250, 220, 7, 33, 7),
    "Lassi (salted)": ("1 glass", 250, 130, 7, 10, 7),
    "Milk (full-fat)": ("1 glass", 240, 150, 8, 12, 8),
    "Chai (milk + sugar)": ("1 cup", 150, 70, 2, 10, 2.5),
    "Chai (milk, no sugar)": ("1 cup", 150, 45, 2, 3.5, 2.5),
    "Cold drink": ("1 glass", 250, 105, 0, 27, 0),
    "Samosa": ("1 piece", 80, 260, 5, 25, 16),
    "Pakora": ("4 pieces", 80, 220, 5, 20, 13),
    "Chana chaat": ("1 bowl", 150, 200, 8, 28, 6),
    "Banana": ("1 medium", 118, 105, 1.3, 27, 0.4),
    "Apple": ("1 medium", 180, 95, 0.5, 25, 0.3),
    "Mango": ("1 cup", 165, 100, 1.4, 25, 0.6),
    "Orange": ("1 medium", 130, 62, 1.2, 15, 0.2),
    "Dates (khajoor)": ("3 pieces", 24, 66, 0.6, 18, 0),
    "Almonds": ("10 pieces", 12, 70, 2.5, 2.6, 6),
    "Tea biscuits": ("2 pieces", 20, 90, 1.2, 14, 3.5),
    "Rusk": ("2 pieces", 20, 80, 2, 14, 2),
    "Kheer": ("1 bowl", 150, 230, 6, 35, 8),
    "Gulab jamun": ("1 piece", 50, 150, 2, 22, 6),
}

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


# ---------- Saving & loading (one JSON file per user name) ----------
def data_path(user):
    safe = re.sub(r"[^a-z0-9_]", "", user.lower()) or "guest"
    return DATA_DIR / f"{safe}.json"


def load(user):
    p = data_path(user)
    d = json.loads(p.read_text()) if p.exists() else {}
    for k in ("profile", "custom", "log", "weights", "water"):
        d.setdefault(k, {})
    return d


def save():
    data_path(st.session_state.user).write_text(json.dumps(st.session_state.data, indent=1))


# ---------- Calculations ----------
def to_cm(unit, cm, ft, inch):
    return cm if unit == "cm" else round((ft * 12 + inch) * 2.54, 1)


def calc_target(p):
    """Mifflin-St Jeor. Returns None when no target should be given."""
    if p["age"] < 18 or p.get("pregnant_or_bf"):
        return None
    sex_adj = 5 if p["sex"] == "Male" else -161
    bmr = 10 * p["weight"] + 6.25 * p["height"] - 5 * p["age"] + sex_adj
    factor = ACTIVITY[p["activity"]]
    tdee = bmr * factor
    adj = GOALS[p["goal"]]
    floor = MIN_KCAL[p["sex"]]
    return dict(bmr=bmr, factor=factor, tdee=tdee, adj=adj, floor=floor, sex_adj=sex_adj,
                target=max(round(tdee + adj), floor), raised=(tdee + adj) < floor)


def all_foods():
    foods = dict(FOODS)
    foods.update({k: tuple(v) for k, v in st.session_state.data["custom"].items()})
    return foods


def day_total(entries):
    t = dict(kcal=0, p=0, c=0, f=0)
    for e in entries:
        for k in t:
            t[k] += e["per"][k] * e["servings"]
    return t


def streak(log):
    d, n = date.today(), 0
    if not log.get(d.isoformat()):
        d -= timedelta(days=1)
    while log.get(d.isoformat()):
        n, d = n + 1, d - timedelta(days=1)
    return n


# ---------- Small HTML helpers ----------
def stat(label, value, sub="", color="#10b981"):
    return (f'<div class="stat"><div class="lbl"><span class="pip" style="background:{color}"></span>{label}</div>'
            f'<div class="val">{value}</div><div class="sub">{sub}</div></div>')


def mini(label, value, color):
    return (f'<div class="mini"><div class="k"><span class="pip" style="background:{color}"></span>{label}</div>'
            f'<div class="v">{value}</div></div>')


def sec(text):
    st.markdown(f'<div class="sec">{text}</div>', unsafe_allow_html=True)


def stepper(steps):
    out, pending = "", True
    for i, (text, ok) in enumerate(steps):
        cls = "done" if ok else ("now" if pending else "")
        pending = pending and ok
        out += f'<div class="dot {cls}">{"✓" if ok else i + 1}</div><div class="slabel">{text}</div>'
        if i < len(steps) - 1:
            out += f'<div class="line {"done" if ok else ""}"></div>'
    return f'<div class="stepper">{out}</div>'


def ring(eaten, target):
    if target:
        pct = min(eaten / target, 1) * 100
        over = eaten > target
        col = "#f59e0b" if over else "#10b981"
        big = f"+{eaten - target:.0f}" if over else f"{target - eaten:.0f}"
        small = "kcal above target" if over else f"kcal left of {target}"
    else:
        pct, col, big, small = 100, "#0ea5e9", f"{eaten:.0f}", "kcal eaten today"
    return (f'<div class="ringwrap"><div class="ring" style="background:conic-gradient({col} {pct}%,'
            f'rgba(128,128,128,.22) 0)"></div><div class="ringtxt"><div class="big">{big}</div>'
            f'<div class="small">{small}</div></div></div>')


# ---------- Groq (free model) ----------
def ask_groq(system, prompt):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        try:
            key = st.secrets["GROQ_API_KEY"]
        except Exception:
            key = None
    if not key:
        return None, "AI is not set up yet. Add GROQ_API_KEY in the app's secrets."
    try:
        from groq import Groq
        model = os.getenv("GROQ_MODEL") or GROQ_MODEL
        r = Groq(api_key=key).chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            temperature=0.4, max_tokens=1200)  # extra room: this model "thinks" before answering
        text = (r.choices[0].message.content or "").strip()
        return (text, None) if text else (None, "AI returned an empty answer. Please try again.")
    except Exception as e:
        return None, f"AI could not answer right now ({type(e).__name__}). Please try again."


def ai_estimate():
    name = st.session_state.get("cf_name", "").strip()
    portion = st.session_state.get("cf_portion", "").strip()
    if not name:
        st.session_state.ai_msg = "Type the food name first."
        return
    text, err = ask_groq(
        "You estimate nutrition for common South Asian foods. Reply with ONLY a JSON object: "
        '{"grams":number,"kcal":number,"protein":number,"carbs":number,"fat":number} for ONE portion.',
        f"Food: {name}. Portion: {portion or 'one typical serving'}.")
    if err:
        st.session_state.ai_msg = err
        return
    try:
        d = json.loads(re.search(r"\{.*\}", text, re.S).group())
        st.session_state.update(cf_grams=float(d["grams"]), cf_kcal=float(d["kcal"]),
                                cf_p=float(d["protein"]), cf_c=float(d["carbs"]), cf_f=float(d["fat"]))
        st.session_state.ai_msg = "AI estimate filled in below. It is approximate, so please check it."
    except Exception:
        st.session_state.ai_msg = "Could not read the AI answer. Please enter the values yourself."


# ---------- Sidebar ----------
with st.sidebar:
    st.header("🥗 Calorie Tracker")
    user = st.text_input("Your name (keeps your data separate)", value="guest")
    st.caption("Calorie values are approximate. This app is not medical advice.")
if st.session_state.get("user") != user:
    st.session_state.user = user
    st.session_state.data = load(user)
data = st.session_state.data
for _k in ("profile", "custom", "log", "weights", "water"):
    data.setdefault(_k, {})
profile = data["profile"]
target = calc_target(profile) if profile else None
today = date.today().isoformat()
foods = all_foods()

tabs = st.tabs(["🏠 Home", "🍽️ Log", "👤 Profile", "📖 Food guide", "📈 Progress", "➕ My foods"])
tab_home, tab_log, tab_profile, tab_guide, tab_progress, tab_foods = tabs

# =====================================================  HOME
with tab_home:
    sk = streak(data["log"])
    badge = f"🔥 {sk}-day streak" if sk else "🌱 Log a meal to start your streak"
    st.markdown(f'<div class="hero"><div class="hero-t">Hello, {user.title()} 👋</div>'
                f'<div class="hero-s">{date.today():%A, %d %B %Y}</div><div class="hero-b">{badge}</div></div>',
                unsafe_allow_html=True)

    has_log = any(data["log"].values())
    st.markdown(stepper([("Profile", bool(profile)), ("Log meals", has_log),
                         ("Progress", has_log and bool(profile))]), unsafe_allow_html=True)
    if not profile:
        st.markdown('<div class="hint">👉 <b>Start here:</b> open the <b>Profile</b> tab, fill in your details '
                    'and press Save. Your daily target will appear on this page.</div>', unsafe_allow_html=True)
    elif not data["log"].get(today):
        st.markdown('<div class="hint">👉 <b>Next:</b> open the <b>Log</b> tab and add what you ate today.</div>',
                    unsafe_allow_html=True)

    t_today = day_total(data["log"].get(today, []))
    eaten = t_today["kcal"]
    minis = mini("Eaten", f"{eaten:.0f} kcal", "#10b981")
    if target:
        minis += mini("Daily target", f"{target['target']} kcal", "#0ea5e9")
        minis += mini("Remaining", f"{max(target['target'] - eaten, 0):.0f} kcal", "#8b5cf6")
    st.markdown(f'<div class="card"><div class="panel">{ring(eaten, target["target"] if target else None)}'
                f'<div class="minis">{minis}</div></div></div>', unsafe_allow_html=True)
    if target and eaten > target["target"]:
        st.info("You are a little above today's target, and that is completely okay. "
                "One day does not define your progress. Just carry on tomorrow. 💚")
    if profile and not target:
        st.info("No calorie target is shown for your situation. Please speak with a registered dietitian. "
                "You can still log meals to keep a record.")

    sec("Macros today")
    macro_html = ""
    for label, key, kc, col in [("Protein", "p", 4, C_PROTEIN), ("Carbs", "c", 4, C_CARBS), ("Fat", "f", 9, C_FAT)]:
        share = t_today[key] * kc / eaten * 100 if eaten else 0
        macro_html += (
            f'<div class="stat"><div class="lbl"><span class="pip" style="background:{col}"></span>{label}</div>'
            f'<div class="val">{t_today[key]:.0f} g</div><div class="sub">{share:.0f}% of calories</div>'
            f'<div class="bar"><div style="width:{share:.0f}%;background:{col}"></div></div></div>')
    st.markdown(f'<div class="grid">{macro_html}</div>', unsafe_allow_html=True)

    sec("Water 💧")
    water = data["water"].get(today, 0)
    with st.container(border=True):
        w1, w2, w3 = st.columns([1, 2, 1])
        if w1.button("➖", key="w_minus") and water > 0:
            data["water"][today] = water - 1
            save()
            st.rerun()
        w2.markdown(f"<div style='text-align:center;font-size:1.3rem;padding-top:4px'>"
                    f"{'💧' * water or '—'}<br><small>{water} of {WATER_GOAL} glasses</small></div>",
                    unsafe_allow_html=True)
        if w3.button("➕", key="w_plus"):
            data["water"][today] = water + 1
            save()
            st.rerun()

    sec("Last 7 days")
    days = [date.today() - timedelta(days=i) for i in range(6, -1, -1)]
    kcals = [day_total(data["log"].get(d.isoformat(), []))["kcal"] for d in days]
    logged = [k for k in kcals if k > 0]
    g = stat("Day streak", f"{sk} 🔥", "days logged in a row", "#f59e0b")
    g += stat("7-day average", f"{sum(logged) / len(logged):.0f}" if logged else "—", "kcal on logged days", "#ec4899")
    st.markdown(f'<div class="grid">{g}</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.bar_chart(pd.DataFrame({"Calories": kcals}, index=[d.strftime("%a %d") for d in days]), color="#10b981")
        if target:
            st.caption(f"Daily target: {target['target']} kcal")

    sec("Friendly tip")
    if st.button("✨ Get a tip from AI", type="primary"):
        summary = (f"Calories eaten today: {eaten:.0f}. Protein {t_today['p']:.0f} g, carbs {t_today['c']:.0f} g, "
                   f"fat {t_today['f']:.0f} g. Target: {target['target'] if target else 'not set'}. "
                   f"Foods: {', '.join(e['food'] for e in data['log'].get(today, [])) or 'none yet'}.")
        tip, err = ask_groq(
            "You are a kind nutrition helper for Pakistani home-style meals. Give 2-3 short, practical, "
            "encouraging sentences. Never shame, never use words like bad, cheat, guilty or failure. "
            "Do not give medical advice.", summary)
        if tip:
            st.success(tip)
        else:
            st.warning(err)

# =====================================================  LOG
with tab_log:
    st.subheader("What did you eat?")
    day = st.date_input("Date", date.today(), max_value=date.today()).isoformat()
    meal = st.radio("Meal", [f"{e} {m}" for m, e in MEALS.items()], horizontal=True).split(" ", 1)[1]
    fname = st.selectbox("Food (type to search)", list(foods))
    servings = st.number_input("How many portions?", 0.25, 20.0, 1.0, step=0.25)
    portion, grams, k, p_, c_, f_ = foods[fname]
    st.markdown(f'<div class="preview"><b>{servings:g} × {portion}</b> ({grams * servings:.0f} g) = '
                f'<b>{k * servings:.0f} kcal</b> · Protein {p_ * servings:.0f} g · Carbs {c_ * servings:.0f} g · '
                f'Fat {f_ * servings:.0f} g</div>', unsafe_allow_html=True)

    def add_entry(name, n, meal_name):
        pt, _, kk, pp, cc, ff = foods[name]
        data["log"].setdefault(day, []).append(dict(
            id=uuid.uuid4().hex[:8], meal=meal_name, food=name, servings=n, portion=pt,
            per=dict(kcal=kk, p=pp, c=cc, f=ff)))
        save()
        st.rerun()

    if st.button("➕ Add to my log", type="primary"):
        add_entry(fname, servings, meal)

    recent = []
    for d_ in sorted(data["log"], reverse=True):
        for e in reversed(data["log"][d_]):
            if e["food"] in foods and e["food"] not in recent:
                recent.append(e["food"])
    if recent:
        st.caption(f"⚡ Quick add (1 portion to {meal}):")
        cols = st.columns(2)
        for i, name in enumerate(recent[:4]):
            if cols[i % 2].button(name, key=f"q{i}"):
                add_entry(name, 1.0, meal)

    st.divider()
    entries = data["log"].get(day, [])
    if not entries:
        st.caption("Nothing logged for this day yet.")
    else:
        tot = day_total(entries)
        st.markdown(f"**Total for the day: {tot['kcal']:.0f} kcal**")
    for m, emoji in MEALS.items():
        items = [e for e in entries if e["meal"] == m]
        if not items:
            continue
        st.markdown(f'<div class="mealhead">{emoji} {m} · {day_total(items)["kcal"]:.0f} kcal</div>',
                    unsafe_allow_html=True)
        for e in items:
            kcal = e["per"]["kcal"] * e["servings"]
            with st.expander(f"{e['food']} × {e['servings']:g} — {kcal:.0f} kcal"):
                new_s = st.number_input("Portions", 0.25, 20.0, float(e["servings"]), step=0.25, key=f"s{e['id']}")
                new_m = st.selectbox("Meal", list(MEALS), index=list(MEALS).index(e["meal"]), key=f"m{e['id']}")
                b1, b2 = st.columns(2)
                if b1.button("💾 Save changes", key=f"save{e['id']}"):
                    e["servings"], e["meal"] = new_s, new_m
                    save()
                    st.rerun()
                if b2.button("🗑️ Delete", key=f"del{e['id']}"):
                    data["log"][day] = [x for x in entries if x["id"] != e["id"]]
                    save()
                    st.rerun()

# =====================================================  PROFILE
with tab_profile:
    st.subheader("About you")
    sex = st.radio("Sex", ["Male", "Female"], horizontal=True,
                   index=["Male", "Female"].index(profile.get("sex", "Male")))
    with st.form("profile_form"):
        age = st.number_input("Age", 1, 100, int(profile.get("age", 25)))
        unit = st.radio("Height unit", ["cm", "ft/in"], horizontal=True)
        if unit == "cm":
            cm, ft, inch = st.number_input("Height (cm)", 100.0, 230.0, float(profile.get("height", 165.0))), 0, 0
        else:
            c1, c2 = st.columns(2)
            ft, inch, cm = c1.number_input("Feet", 3, 7, 5), c2.number_input("Inches", 0, 11, 6), 0
        weight = st.number_input("Weight (kg)", 30.0, 250.0, float(profile.get("weight", 70.0)), step=0.5)
        activity = st.selectbox("Activity level", list(ACTIVITY),
                                index=list(ACTIVITY).index(profile.get("activity", list(ACTIVITY)[0])))
        goal = st.selectbox("Goal", list(GOALS), index=list(GOALS).index(profile.get("goal", list(GOALS)[0])))
        preg = False
        if sex == "Female":
            preg = st.checkbox("I am pregnant or breastfeeding", value=profile.get("pregnant_or_bf", False))
        if st.form_submit_button("💾 Save profile", type="primary"):
            data["profile"] = dict(age=age, sex=sex, height=to_cm(unit, cm, ft, inch), weight=weight,
                                   activity=activity, goal=goal, pregnant_or_bf=preg)
            save()
            st.rerun()

    if profile:
        if profile["age"] < 18 or profile.get("pregnant_or_bf"):
            st.info("For under-18s, and during pregnancy or breastfeeding, calorie needs are different and "
                    "important. Please speak with a registered dietitian or your doctor. "
                    "You can still use the food log to keep a record of what you eat.")
        else:
            t = target
            sec("How your daily target is calculated")
            st.markdown(
                f"1. **BMR** (Mifflin-St Jeor) = 10 × {profile['weight']} + 6.25 × {profile['height']} "
                f"− 5 × {profile['age']} {'+ 5' if t['sex_adj'] == 5 else '− 161'} = **{t['bmr']:.0f} kcal**\n"
                f"2. **Maintenance** = BMR × {t['factor']} (activity) = **{t['tdee']:.0f} kcal**\n"
                f"3. **Goal adjustment** = {t['adj']:+d} kcal\n"
                f"4. **Daily target** = **{t['target']} kcal**")
            if t["raised"]:
                st.warning(f"The goal would put you below the safe minimum, so your target is set to "
                           f"{t['floor']} kcal. Please see a dietitian for a plan below this level.")

# =====================================================  FOOD GUIDE
with tab_guide:
    st.subheader("Food guide")
    st.caption("Browse every food and its nutrition per portion.")
    q = st.text_input("🔍 Search a food")
    order = st.selectbox("Sort by", ["Name", "Calories (low to high)", "Protein (high to low)"])
    rows = [dict(Food=n, Portion=v[0], Grams=v[1], Calories=v[2], Protein=v[3], Carbs=v[4], Fat=v[5])
            for n, v in foods.items() if q.lower() in n.lower()]
    df = pd.DataFrame(rows)
    if df.empty:
        st.caption("No food found. You can add it in the My foods tab.")
    else:
        df = df.sort_values({"Name": "Food", "Calories (low to high)": "Calories",
                             "Protein (high to low)": "Protein"}[order],
                            ascending=order != "Protein (high to low)")
        st.dataframe(df, hide_index=True)

# =====================================================  PROGRESS
with tab_progress:
    st.subheader("Your progress")
    sec("Weight")
    wt = st.number_input("Today's weight (kg)", 30.0, 250.0, float(profile.get("weight", 70.0)), step=0.1)
    if st.button("💾 Save weight", type="primary"):
        data["weights"][today] = wt
        if profile:
            profile["weight"] = wt  # keeps your target up to date
        save()
        st.rerun()
    if data["weights"]:
        wdf = pd.DataFrame({"Weight (kg)": pd.Series(data["weights"])}).sort_index()
        st.line_chart(wdf, color="#0ea5e9")
        if len(wdf) > 1:
            ch = wdf.iloc[-1, 0] - wdf.iloc[0, 0]
            st.caption(f"Change since your first entry: {ch:+.1f} kg. Weight moves up and down daily, "
                       "so look at the overall direction over weeks.")
    else:
        st.caption("Save your weight now and then to see your trend here.")

    sec("Last 30 days (calories)")
    d30 = [date.today() - timedelta(days=i) for i in range(29, -1, -1)]
    k30 = [day_total(data["log"].get(d.isoformat(), []))["kcal"] for d in d30]
    st.bar_chart(pd.DataFrame({"Calories": k30}, index=[d.strftime("%d %b") for d in d30]), color="#10b981")
    days_logged = sum(1 for k in k30 if k > 0)
    st.caption(f"You logged {days_logged} of the last 30 days. Every logged day helps. 🌱")

# =====================================================  MY FOODS
with tab_foods:
    st.subheader("Add your own food")
    st.text_input("Food name", key="cf_name")
    st.text_input("Portion (e.g. 1 bowl)", key="cf_portion")
    st.button("✨ Estimate with AI", on_click=ai_estimate)
    if st.session_state.get("ai_msg"):
        st.caption(st.session_state.ai_msg)
    c1, c2 = st.columns(2)
    c1.number_input("Grams per portion", 0.0, 2000.0, key="cf_grams")
    c2.number_input("Calories", 0.0, 3000.0, key="cf_kcal")
    c3, c4, c5 = st.columns(3)
    c3.number_input("Protein (g)", 0.0, 300.0, key="cf_p")
    c4.number_input("Carbs (g)", 0.0, 500.0, key="cf_c")
    c5.number_input("Fat (g)", 0.0, 300.0, key="cf_f")
    if st.button("💾 Save my food", type="primary"):
        n = st.session_state.cf_name.strip()
        if not n:
            st.error("Please enter a food name.")
        else:
            data["custom"][n] = [st.session_state.cf_portion or "1 portion", st.session_state.cf_grams,
                                 st.session_state.cf_kcal, st.session_state.cf_p,
                                 st.session_state.cf_c, st.session_state.cf_f]
            save()
            st.success(f"Saved “{n}”. You can now pick it in the Log tab.")
    if data["custom"]:
        st.markdown("**Your foods**")
        for n in list(data["custom"]):
            a, b = st.columns([3, 1])
            a.write(f"{n} — {data['custom'][n][2]:.0f} kcal per {data['custom'][n][0]}")
            if b.button("Delete", key=f"cd_{n}"):
                del data["custom"][n]
                save()
                st.rerun()
