# -*- coding: utf-8 -*-
"""ITALIAN PIZZA MASTER – BY ABDO RASHED (Chef Abdo Rashed). تطبيق شخصي: Streamlit + SQLite."""
import sqlite3, hashlib, hmac, os, json
import pandas as pd
import streamlit as st
from data import PIZZAS, DOUGHS, SAUCES, TOPPINGS

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pizza.db")
st.set_page_config(page_title="Italian Pizza Master", page_icon="🍕", layout="wide")

st.markdown("""<style>
.stApp{background:#fbf8f1}
h1,h2,h3{color:#1f6b3a}
.hero{background:linear-gradient(90deg,#1f6b3a 33%,#fff 33% 66%,#c8102e 66%);padding:3px;border-radius:12px;margin-bottom:12px}
.hero div{background:#fffdf8;border-radius:10px;padding:12px;text-align:center}
.hero b{font-size:1.3rem;color:#1f1f1f}
section[data-testid=stSidebar]{background:#f0ebdd}
</style>""", unsafe_allow_html=True)

def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.executescript("""CREATE TABLE IF NOT EXISTS fav(rid TEXT PRIMARY KEY);
    CREATE TABLE IF NOT EXISTS notes(rid TEXT PRIMARY KEY, txt TEXT);
    CREATE TABLE IF NOT EXISTS custom(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, body TEXT);
    CREATE TABLE IF NOT EXISTS cfg(k TEXT PRIMARY KEY, v TEXT);""")
    return c

def getcfg(k):
    r = db().execute("SELECT v FROM cfg WHERE k=?", (k,)).fetchone(); return r["v"] if r else None
def setcfg(k, v):
    c = db(); c.execute("REPLACE INTO cfg VALUES(?,?)", (k, v)); c.commit()
def hashpw(pw, salt=None):
    salt = salt or os.urandom(16).hex()
    return salt + ":" + hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 200_000).hex()
def checkpw(pw, stored):
    salt = stored.split(":")[0]; return hmac.compare_digest(hashpw(pw, salt), stored)

# ---------- قفل كلمة المرور ----------
stored = getcfg("pw")
if stored and not st.session_state.get("ok"):
    st.title("🔒 Italian Pizza Master")
    pw = st.text_input("كلمة المرور / Password", type="password")
    if st.button("دخول / Enter"):
        if checkpw(pw, stored): st.session_state.ok = True; st.rerun()
        else: st.error("كلمة المرور خاطئة")
    st.stop()

# ---------- اللغة ----------
EN = {"وصفات":"Recipes","عجائن":"Doughs","صلصات وأجبان":"Sauces & Cheese","حشوات":"Toppings","حاسبة العجين":"Dough Calculator",
"التكلفة":"Food Cost","المفضلة":"Favorites","وصفاتي":"My Recipes","الإعدادات":"Settings"}
lang = st.sidebar.radio("Language / اللغة", ["العربية","English"], horizontal=True)
T = (lambda s: EN.get(s, s)) if lang == "English" else (lambda s: s)
st.sidebar.markdown("### 🍕 ITALIAN PIZZA MASTER\n**BY ABDO RASHED**")
page = st.sidebar.radio("القائمة", list(EN.keys()), format_func=T)
st.markdown('<div class="hero"><div><b>ITALIAN PIZZA MASTER – BY ABDO RASHED</b><br>Chef Abdo Rashed</div></div>', unsafe_allow_html=True)

def show_pizza(p):
    c = db()
    isfav = c.execute("SELECT 1 FROM fav WHERE rid=?", (p["id"],)).fetchone()
    st.subheader(f'{p["it"]} — {p["en"]}')
    st.caption(f'الأصل: {p["region"]}')
    st.write(p["desc"])
    img = os.path.join(os.path.dirname(DB), "images", p["id"] + ".jpg")
    if os.path.exists(img): st.image(img, use_container_width=True)
    a, b, d, e = st.columns(4)
    a.metric("Hydration", f'{p["hyd"]}%'); b.metric("ملح", f'{p["salt"]}%')
    d.metric("خميرة طازجة", f'{p["yeast"]}%'); e.metric("زيت", f'{p["oil"]}%' if p["oil"] else "—")
    df = pd.DataFrame(p["ing"], columns=["المكون","الكمية (غ)"]); st.table(df)
    st.markdown(f'**مقادير العجين لكل 1 كجم دقيق:** دقيق 1000 غ | ماء {p["hyd"]*10:.0f} مل | ملح {p["salt"]*10:.0f} غ | خميرة {p["yeast"]*10:.1f} غ | زيت {p["oil"]*10:.0f} غ')
    for lab, k in [("الدقيق وقوته W","flour"),("حرارة الماء","temp"),("التخمير الساخن","ferm"),("التخمير البارد","cold"),
                   ("التشكيل","shape"),("الفرد","stretch"),("الصلصة والجبن","top"),("حرارة الفرن","oven"),
                   ("وقت الخَبز","bake"),("علامات النجاح","ok"),("أخطاء شائعة","bad")]:
        st.markdown(f"**{lab}:** {p[k]}")
    if st.button("❤️ إزالة من المفضلة" if isfav else "🤍 إضافة للمفضلة", key="f"+p["id"]):
        c.execute("DELETE FROM fav WHERE rid=?" if isfav else "INSERT INTO fav VALUES(?)", (p["id"],)); c.commit(); st.rerun()
    n = c.execute("SELECT txt FROM notes WHERE rid=?", (p["id"],)).fetchone()
    txt = st.text_area("ملاحظاتي", n["txt"] if n else "", key="n"+p["id"])
    if st.button("حفظ الملاحظة", key="s"+p["id"]):
        c.execute("REPLACE INTO notes VALUES(?,?)", (p["id"], txt)); c.commit(); st.success("تم الحفظ")
    up = st.file_uploader("صورة خاصة بي", type=["jpg","jpeg","png"], key="u"+p["id"])
    if up:
        os.makedirs(os.path.dirname(img), exist_ok=True); open(img, "wb").write(up.getvalue()); st.success("تم حفظ الصورة")

if page == "وصفات":
    q = st.text_input("🔎 بحث"); regions = ["الكل"] + sorted({p["region"] for p in PIZZAS})
    reg = st.selectbox("المنطقة", regions)
    res = [p for p in PIZZAS if (reg == "الكل" or p["region"] == reg) and q.lower() in (p["it"]+p["en"]+p["desc"]+p["region"]).lower()]
    for p in res:
        with st.expander(f'🍕 {p["it"]} · {p["region"]}'): show_pizza(p)
elif page == "عجائن":
    for k, v in DOUGHS.items():
        with st.expander(k): st.write(v)
elif page == "صلصات وأجبان":
    for k, v in SAUCES.items():
        with st.expander(k): st.write(v)
elif page == "حشوات":
    for k, v in TOPPINGS.items():
        with st.expander(k): st.write(v)
elif page == "حاسبة العجين":
    c1, c2 = st.columns(2)
    n = c1.number_input("عدد الكرات", 1, 500, 6); w = c2.number_input("وزن الكرة (غ)", 80, 1000, 250, 10)
    h = c1.slider("Hydration %", 50.0, 90.0, 62.0, 0.5); s = c2.slider("ملح %", 1.5, 3.5, 2.8, 0.1)
    y = c1.slider("خميرة طازجة %", 0.02, 2.0, 0.2, 0.02); o = c2.slider("زيت %", 0.0, 6.0, 0.0, 0.5)
    total = n * w; flour = total / (1 + (h + s + y + o) / 100)
    df = pd.DataFrame({"المكون": ["دقيق","ماء","ملح","خميرة طازجة","زيت"],
        "غرام": [flour, flour*h/100, flour*s/100, flour*y/100, flour*o/100]}).round(1)
    st.table(df); st.info(f"الإجمالي {total} غ — ضع الخميرة الجافة النشطة = ثلث وزن الطازجة تقريباً.")
elif page == "التكلفة":
    base = pd.DataFrame({"المكون":["دقيق","موزاريلا","صلصة"],"الكمية (غ)":[150.0,100.0,60.0],"سعر الكيلو":[30.0,250.0,60.0]})
    ed = st.data_editor(base, num_rows="dynamic", use_container_width=True)
    price = st.number_input("سعر البيع", 0.0, 100000.0, 150.0)
    cost = float((ed["الكمية (غ)"] * ed["سعر الكيلو"] / 1000).sum())
    a, b, c3 = st.columns(3)
    a.metric("تكلفة البيتزا", f"{cost:.2f}")
    b.metric("Food Cost %", f"{cost/price*100:.1f}%" if price else "—")
    c3.metric("Profit Margin", f"{(price-cost)/price*100:.1f}%" if price else "—")
    st.caption("المثالي للبيتزا: Food Cost بين 20% و30%.")
    t = st.number_input("هامش الربح المستهدف % لحساب سعر مقترح", 10.0, 90.0, 70.0)
    st.success(f"السعر المقترح: {cost/(1-t/100):.2f}")
elif page == "المفضلة":
    ids = [r["rid"] for r in db().execute("SELECT rid FROM fav")]
    for p in PIZZAS:
        if p["id"] in ids:
            with st.expander(p["it"]): show_pizza(p)
    if not ids: st.info("لا مفضلات بعد")
elif page == "وصفاتي":
    c = db()
    with st.form("new"):
        t = st.text_input("اسم الوصفة"); b = st.text_area("المقادير والطريقة", height=200)
        if st.form_submit_button("حفظ") and t: c.execute("INSERT INTO custom(title,body) VALUES(?,?)", (t, b)); c.commit(); st.rerun()
    for r in c.execute("SELECT * FROM custom ORDER BY id DESC"):
        with st.expander(r["title"]):
            st.write(r["body"])
            if st.button("حذف", key=f'd{r["id"]}'): c.execute("DELETE FROM custom WHERE id=?", (r["id"],)); c.commit(); st.rerun()
elif page == "الإعدادات":
    st.subheader("🔒 كلمة المرور")
    p1 = st.text_input("كلمة مرور جديدة", type="password")
    if st.button("تعيين") and len(p1) >= 6: setcfg("pw", hashpw(p1)); st.success("تم التفعيل")
    elif p1: st.caption("6 أحرف على الأقل")
    if stored and st.button("إلغاء القفل"): c = db(); c.execute("DELETE FROM cfg WHERE k='pw'"); c.commit(); st.rerun()
    st.subheader("💾 نسخة احتياطية")
    c = db()
    bk = {"fav":[r[0] for r in c.execute("SELECT rid FROM fav")],
          "notes":{r[0]:r[1] for r in c.execute("SELECT rid,txt FROM notes")},
          "custom":[[r[0],r[1]] for r in c.execute("SELECT title,body FROM custom")]}
    st.download_button("تصدير", json.dumps(bk, ensure_ascii=False), "pizza_backup.json", "application/json")
    f = st.file_uploader("استيراد نسخة", type="json")
    if f and st.button("استعادة"):
        d = json.load(f)
        for r in d.get("fav", []): c.execute("INSERT OR IGNORE INTO fav VALUES(?)", (r,))
        for k, v in d.get("notes", {}).items(): c.execute("REPLACE INTO notes VALUES(?,?)", (k, v))
        for t, b in d.get("custom", []): c.execute("INSERT INTO custom(title,body) VALUES(?,?)", (t, b))
        c.commit(); st.success("تمت الاستعادة")
