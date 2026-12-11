import json, os, re, uuid
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Calorie Tracker", page_icon="🥗", layout="centered")

# ---------- Look & feel (works in light and dark mode) ----------
st.markdown("""
<style>
.stButton > button, .stFormSubmitButton > button {
    width: 100%; min-height: 3.2rem; font-size: 1.05rem; font-weight: 600;
    border-radius: 14px;
}
[data-testid="stMetric"] {
    background: rgba(128,128,128,0.12); padding: 14px 16px; border-radius: 14px;
}
button[role="tab"] { font-size: 1.05rem; padding: 12px 14px; }
</style>
""", unsafe_allow_html=True)

# ---------- Constants ----------
MEALS = ["Breakfast", "Lunch", "Dinner", "Snacks"]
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


# ---------- Saving & loading (JSON file per user name) ----------
def data_path(user):
    safe = re.sub(r"[^a-z0-9_]", "", user.lower()) or "guest"
    return DATA_DIR / f"{safe}.json"


def load(user):
    p = data_path(user)
    if p.exists():
        return json.loads(p.read_text())
    return {"profile": {}, "custom": {}, "log": {}}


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
    target = max(round(tdee + adj), floor)
    return dict(bmr=bmr, factor=factor, tdee=tdee, adj=adj, floor=floor,
                target=target, raised=(tdee + adj) < floor, sex_adj=sex_adj)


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
        r = Groq(api_key=key).chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            temperature=0.4, max_tokens=300)
        return r.choices[0].message.content.strip(), None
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


# ---------- Sidebar: who is using the app ----------
with st.sidebar:
    st.header("🥗 Calorie Tracker")
    user = st.text_input("Your name (keeps your data separate)", value="guest")
if st.session_state.get("user") != user:
    st.session_state.user = user
    st.session_state.data = load(user)
data = st.session_state.data
profile = data["profile"]
target = calc_target(profile) if profile else None
today = date.today().isoformat()

tab_dash, tab_log, tab_profile, tab_foods = st.tabs(["📊 Dashboard", "🍽️ Food log", "👤 Profile", "➕ My foods"])

# ---------- Profile ----------
with tab_profile:
    st.subheader("Your profile")
    sex = st.radio("Sex", ["Male", "Female"], horizontal=True,
                   index=["Male", "Female"].index(profile.get("sex", "Male")))
    with st.form("profile_form"):
        age = st.number_input("Age", 1, 100, int(profile.get("age", 25)))
        unit = st.radio("Height unit", ["cm", "ft/in"], horizontal=True)
        if unit == "cm":
            cm, ft, inch = st.number_input("Height (cm)", 100.0, 230.0, float(profile.get("height", 165.0))), 0, 0
        else:
            c1, c2 = st.columns(2)
            ft = c1.number_input("Feet", 3, 7, 5)
            inch = c2.number_input("Inches", 0, 11, 6)
            cm = 0
        weight = st.number_input("Weight (kg)", 30.0, 250.0, float(profile.get("weight", 70.0)), step=0.5)
        activity = st.selectbox("Activity level", list(ACTIVITY),
                                index=list(ACTIVITY).index(profile.get("activity", list(ACTIVITY)[0])))
        goal = st.selectbox("Goal", list(GOALS), index=list(GOALS).index(profile.get("goal", list(GOALS)[0])))
        preg = False
        if sex == "Female":
            preg = st.checkbox("I am pregnant or breastfeeding", value=profile.get("pregnant_or_bf", False))
        if st.form_submit_button("Save profile"):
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
            st.markdown("#### How your daily target is calculated")
            st.markdown(
                f"1. **BMR** (Mifflin-St Jeor) = 10 × {profile['weight']} + 6.25 × {profile['height']} "
                f"− 5 × {profile['age']} {'+ 5' if t['sex_adj'] == 5 else '− 161'} = **{t['bmr']:.0f} kcal**\n"
                f"2. **Maintenance** = BMR × {t['factor']} (activity) = **{t['tdee']:.0f} kcal**\n"
                f"3. **Goal adjustment** = {t['adj']:+d} kcal\n"
                f"4. **Daily target** = **{t['target']} kcal**")
            if t["raised"]:
                st.warning(f"The goal would put you below the safe minimum, so your target is set to "
                           f"{t['floor']} kcal. Please see a dietitian for a plan below this level.")

# ---------- Food log ----------
with tab_log:
    st.subheader("Food log")
    day = st.date_input("Date", date.today(), max_value=date.today()).isoformat()
    foods = all_foods()
    with st.form("add_food", clear_on_submit=True):
        meal = st.selectbox("Meal", MEALS)
        fname = st.selectbox("Food (type to search)", list(foods))
        servings = st.number_input("Number of portions", 0.25, 20.0, 1.0, step=0.25)
        if st.form_submit_button("➕ Add to log"):
            _, _, k, p_, c_, f_ = foods[fname]
            data["log"].setdefault(day, []).append(dict(
                id=uuid.uuid4().hex[:8], meal=meal, food=fname, servings=servings,
                portion=foods[fname][0], per=dict(kcal=k, p=p_, c=c_, f=f_)))
            save()
            st.rerun()

    entries = data["log"].get(day, [])
    if not entries:
        st.caption("Nothing logged for this day yet.")
    for m in MEALS:
        items = [e for e in entries if e["meal"] == m]
        if not items:
            continue
        st.markdown(f"**{m}** — {day_total(items)['kcal']:.0f} kcal")
        for e in items:
            kcal = e["per"]["kcal"] * e["servings"]
            with st.expander(f"{e['food']} × {e['servings']:g} ({e['portion']}) — {kcal:.0f} kcal"):
                new_s = st.number_input("Portions", 0.25, 20.0, float(e["servings"]), step=0.25, key=f"s{e['id']}")
                new_m = st.selectbox("Meal", MEALS, index=MEALS.index(e["meal"]), key=f"m{e['id']}")
                b1, b2 = st.columns(2)
                if b1.button("💾 Save", key=f"save{e['id']}"):
                    e["servings"], e["meal"] = new_s, new_m
                    save()
                    st.rerun()
                if b2.button("🗑️ Delete", key=f"del{e['id']}"):
                    data["log"][day] = [x for x in entries if x["id"] != e["id"]]
                    save()
                    st.rerun()

# ---------- Custom foods ----------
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
    if st.button("Save my food"):
        n = st.session_state.cf_name.strip()
        if not n:
            st.error("Please enter a food name.")
        else:
            data["custom"][n] = [st.session_state.cf_portion or "1 portion", st.session_state.cf_grams,
                                 st.session_state.cf_kcal, st.session_state.cf_p,
                                 st.session_state.cf_c, st.session_state.cf_f]
            save()
            st.success(f"Saved “{n}”. You can now pick it in the Food log.")
    if data["custom"]:
        st.markdown("**Your foods**")
        for n in list(data["custom"]):
            a, b = st.columns([3, 1])
            a.write(f"{n} — {data['custom'][n][2]:.0f} kcal per {data['custom'][n][0]}")
            if b.button("Delete", key=f"cd_{n}"):
                del data["custom"][n]
                save()
                st.rerun()

# ---------- Dashboard ----------
with tab_dash:
    st.subheader("Today")
    t_today = day_total(data["log"].get(today, []))
    eaten = t_today["kcal"]
    if target:
        remaining = target["target"] - eaten
        c1, c2, c3 = st.columns(3)
        c1.metric("Eaten", f"{eaten:.0f}")
        c2.metric("Target", target["target"])
        c3.metric("Remaining", f"{max(remaining, 0):.0f}")
        st.progress(min(eaten / target["target"], 1.0))
        if remaining < 0:
            st.info(f"You are {-remaining:.0f} kcal above today's target. That is completely okay. "
                    "One day does not define your progress, so just carry on tomorrow.")
    else:
        st.metric("Calories eaten today", f"{eaten:.0f}")
        if not profile:
            st.caption("Fill in your Profile tab to get a daily target.")
        else:
            st.caption("No calorie target is shown for your situation. Please see a dietitian.")

    st.markdown("**Macros today**")
    m1, m2, m3 = st.columns(3)
    for col, label, key, kc in [(m1, "Protein", "p", 4), (m2, "Carbs", "c", 4), (m3, "Fat", "f", 9)]:
        share = f" ({t_today[key] * kc / eaten * 100:.0f}%)" if eaten else ""
        col.metric(label, f"{t_today[key]:.0f} g", share.strip(" ()") + ("%" if share else "") or None,
                   delta_color="off")

    st.markdown("**Last 7 days (calories)**")
    days = [(date.today() - timedelta(days=i)) for i in range(6, -1, -1)]
    df = pd.DataFrame({"Calories": [day_total(data["log"].get(d.isoformat(), []))["kcal"] for d in days]},
                      index=[d.strftime("%a %d") for d in days])
    st.bar_chart(df)
    if target:
        st.caption(f"Daily target: {target['target']} kcal")

    st.markdown("**Friendly tip**")
    if st.button("✨ Get a tip from AI"):
        summary = (f"Calories eaten today: {eaten:.0f}. Protein {t_today['p']:.0f} g, carbs {t_today['c']:.0f} g, "
                   f"fat {t_today['f']:.0f} g. Target: {target['target'] if target else 'not set'}. "
                   f"Foods: {', '.join(e['food'] for e in data['log'].get(today, [])) or 'none yet'}.")
        tip, err = ask_groq(
            "You are a kind nutrition helper for Pakistani home-style meals. Give 2-3 short, practical, "
            "encouraging sentences. Never shame, never use words like bad, cheat, guilty or failure. "
            "Do not give medical advice.", summary)
        st.write(tip or err)

st.sidebar.caption("Calorie values are approximate. This app is not medical advice.")
