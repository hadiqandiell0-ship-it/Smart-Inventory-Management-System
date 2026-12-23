import json
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Smart Inventory Management System", page_icon="📦", layout="wide")

DATA_FILE = Path(__file__).with_name("inventory.json")
USD_TO_JOD = 0.709  # سعر الربط الرسمي: 1 دولار = 0.709 دينار

# ---------------------------------------------------------------- Translations
# key: (English, Arabic)
TEXT = {
    "title": ("Smart Inventory Management System", "نظام إدارة المخزون الذكي"),
    "subtitle": (
        "Track Apple devices by color, monitor valuation, and manage reorder alerts.",
        "تتبّع أجهزة Apple حسب اللون، وراقب قيمة المخزون وتنبيهات إعادة الطلب.",
    ),
    "menu": ("Menu", "القائمة"),
    "currency": ("Currency", "العملة"),
    "dashboard": ("🏠 Dashboard", "🏠 الرئيسية"),
    "inventory": ("📋 Inventory", "📋 المخزون"),
    "add": ("➕ Add Device", "➕ إضافة جهاز"),
    "stock": ("🔄 Sell / Restock", "🔄 بيع / تزويد"),
    "edit": ("✏️ Edit / Delete", "✏️ تعديل / حذف"),
    "charts": ("📊 Charts", "📊 الرسوم البيانية"),
    "skus": ("Total SKUs", "عدد الأصناف"),
    "units": ("Total Units", "إجمالي القطع"),
    "value": ("Inventory Value", "قيمة المخزون"),
    "alerts": ("Low Stock Alerts", "تنبيهات النقص"),
    "low_msg": ("Items at or below the reorder level:", "أصناف وصلت لحد إعادة الطلب أو أقل:"),
    "all_ok": ("All devices are above their reorder level.", "جميع الأجهزة فوق حد إعادة الطلب."),
    "search": ("Search by ID, Model, or Color", "ابحث بالرقم أو الموديل أو اللون"),
    "category": ("Category", "الفئة"),
    "status": ("Status", "الحالة"),
    "all": ("All", "الكل"),
    "in": ("In Stock", "متوفر"),
    "low": ("Low Stock", "مخزون منخفض"),
    "id": ("ID", "الرقم"),
    "model": ("Model", "الموديل"),
    "color": ("Color", "اللون"),
    "qty": ("Quantity", "الكمية"),
    "reorder": ("Reorder Level", "حد إعادة الطلب"),
    "price": ("Unit Price", "سعر القطعة"),
    "total": ("Total Value", "القيمة الإجمالية"),
    "suggested": ("Suggested Restock", "كمية الطلب المقترحة"),
    "download": ("Download CSV Report", "تنزيل تقرير CSV"),
    "item_id": ("Item ID", "رقم الصنف"),
    "model_name": ("Model Name", "اسم الموديل"),
    "add_btn": ("Add Device", "إضافة الجهاز"),
    "no_name": ("Please enter a model name.", "الرجاء إدخال اسم الموديل."),
    "dup_id": ("Item ID already exists.", "رقم الصنف مستخدم مسبقاً."),
    "added": ("Device added.", "تمت إضافة الجهاز."),
    "select": ("Select Device", "اختر الجهاز"),
    "amount": ("Number of units", "عدد القطع"),
    "sell": ("Sell", "بيع"),
    "restock": ("Restock", "تزويد"),
    "not_enough": ("Not enough units in stock.", "الكمية المتوفرة لا تكفي."),
    "stock_done": ("Stock updated.", "تم تحديث الكمية."),
    "save": ("Save Changes", "حفظ التعديلات"),
    "saved": ("Device updated.", "تم تعديل الجهاز."),
    "confirm": ("I confirm deleting this device", "أؤكد حذف هذا الجهاز"),
    "delete": ("Delete Device", "حذف الجهاز"),
    "deleted": ("Device deleted.", "تم حذف الجهاز."),
    "empty": ("No devices yet.", "لا توجد أجهزة بعد."),
    "chart_qty": ("Quantity vs. Reorder Level", "الكمية مقابل حد إعادة الطلب"),
    "chart_value": ("Total Value by Category", "قيمة المخزون حسب الفئة"),
}

COLORS = {
    "Burgundy": "خمري",
    "Black": "أسود",
    "Space Black": "أسود فلكي",
    "Natural Titanium": "تيتانيوم طبيعي",
    "Silver": "فضي",
    "Midnight": "سماء الليل",
    "Starlight": "ضوء النجوم",
}
CATEGORIES = {"iPhone": "آيفون", "MacBook": "ماك بوك", "Apple Watch": "ساعة Apple"}

DEFAULT_ROWS = [
    (101, "iPhone 18 Pro Max", "iPhone", "Burgundy", 9, 1299.0, 5),
    (102, "iPhone 18 Pro Max", "iPhone", "Black", 3, 1299.0, 5),
    (103, "iPhone 18 Pro", "iPhone", "Burgundy", 11, 1149.0, 5),
    (104, "iPhone 18 Pro", "iPhone", "Black", 4, 1149.0, 5),
    (105, 'MacBook Pro 16" (M5 Max)', "MacBook", "Space Black", 6, 2499.0, 3),
    (106, "Apple Watch Series 12", "Apple Watch", "Black", 2, 429.0, 4),
]


# ---------------------------------------------------------------- Data
def load_inventory():
    if DATA_FILE.exists():
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return {int(k): v for k, v in data.items()}
    keys = ("name", "category", "color", "quantity", "price", "reorder_level")
    return {row[0]: dict(zip(keys, row[1:])) for row in DEFAULT_ROWS}


def save_and_rerun(message_key):
    DATA_FILE.write_text(
        json.dumps(st.session_state.inventory, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    st.session_state.flash = message_key
    st.rerun()


if "inventory" not in st.session_state:
    st.session_state.inventory = load_inventory()
inventory = st.session_state.inventory

# ---------------------------------------------------------------- Sidebar
PAGES = ["dashboard", "inventory", "add", "stock", "edit", "charts"]
st.session_state.setdefault("lang", "ar")
st.session_state.setdefault("currency", "JOD")
st.session_state.setdefault("page", "dashboard")


def remember(name):
    st.session_state[name] = st.session_state[f"_{name}"]


def dropdown(label, name, options, format_func):
    """Dropdown that keeps its value when the language changes."""
    st.selectbox(
        label,
        options,
        index=options.index(st.session_state[name]),
        format_func=format_func,
        key=f"_{name}",
        on_change=remember,
        args=(name,),
    )
    return st.session_state[name]


def go(target):
    st.session_state.page = target


# العنوان والقائمة فوق، والإعدادات تحت (نحجز مكان القائمة لأنها تعتمد على اللغة)
header_box = st.sidebar.container()
menu_box = st.sidebar.container()
st.sidebar.divider()
settings_box = st.sidebar.container()

with settings_box:
    lang = dropdown("🌐 اللغة / Language", "lang", ["ar", "en"],
                    lambda x: {"ar": "العربية", "en": "English"}[x])
AR = lang == "ar"


def t(key):
    return TEXT[key][1 if AR else 0]


def color_name(c):
    return COLORS.get(c, c) if AR else c


def category_name(c):
    return CATEGORIES.get(c, c) if AR else c


CURRENCIES = {"JOD": ("Jordanian Dinar", "دينار أردني"), "USD": ("US Dollar", "دولار أمريكي")}
with settings_box:
    currency = dropdown(f"💰 {t('currency')}", "currency", list(CURRENCIES),
                        lambda c: CURRENCIES[c][1 if AR else 0])
rate = USD_TO_JOD if currency == "JOD" else 1.0
symbol = ("د.أ" if AR else "JOD") if currency == "JOD" else "$"

page = st.session_state.page
header_box.subheader(f"📦 {t('menu')}")
for name in PAGES:
    menu_box.button(t(name), key=f"nav_{name}", on_click=go, args=(name,), width="stretch",
                    type="primary" if name == page else "secondary")


def money(usd):
    return f"{usd * rate:,.2f} {symbol}"


# ---------------------------------------------------------------- Style
st.markdown(
    """
    <style>
    .stApp { background-color: #F1F5F9; color: #0F172A; }
    .teal-hero {
        background: linear-gradient(135deg, #092027 0%, #0F4C5C 55%, #146C78 100%);
        border-radius: 16px; padding: 24px 28px; margin-bottom: 18px;
    }
    .teal-hero h1 { margin: 0; font-size: 1.8rem; color: #FFFFFF; }
    .teal-hero p { margin: 8px 0 0 0; color: #D6EBF0; }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF; border: 1px solid #CBD5E1;
        border-radius: 12px; padding: 16px 18px;
    }
    div[data-testid="stMetricValue"] { color: #0F4C5C; font-weight: 700; }
    [data-testid="stMain"] .stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
        background-color: #0F4C5C; color: #FFFFFF; border: none; border-radius: 10px;
    }
    [data-testid="stSidebar"] button[kind="primary"] {
        background-color: #0F4C5C; border-color: #0F4C5C; color: #FFFFFF;
    }
    [data-testid="stSidebar"] .stButton > button {
        justify-content: flex-start; border-radius: 10px; min-height: 2.8rem;
    }
    [data-testid="stSidebar"] .stButton > button > div { justify-content: flex-start; }
    </style>
    """,
    unsafe_allow_html=True,
)
if AR:
    st.markdown(
        """
        <style>
        [data-testid="stMainBlockContainer"], [data-testid="stSidebarContent"] {
            direction: rtl; text-align: right;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    f'<div class="teal-hero"><h1>{t("title")}</h1><p>{t("subtitle")}</p></div>',
    unsafe_allow_html=True,
)

if "flash" in st.session_state:
    st.success(t(st.session_state.pop("flash")))


# ---------------------------------------------------------------- Helpers
def is_low(item):
    return item["quantity"] <= item["reorder_level"]


def build_table():
    rows = []
    for item_id, d in inventory.items():
        rows.append({
            "id": item_id,
            "model": d["name"],
            "category": category_name(d["category"]),
            "color": color_name(d["color"]),
            "qty": d["quantity"],
            "reorder": d["reorder_level"],
            "price": round(d["price"] * rate, 2),
            "total": round(d["quantity"] * d["price"] * rate, 2),
            "status": t("low") if is_low(d) else t("in"),
        })
    cols = ["id", "model", "category", "color", "qty", "reorder", "price", "total", "status"]
    return pd.DataFrame(rows, columns=cols)


def show_table(df):
    labels = {c: t(c) for c in df.columns}
    for c in ("price", "total"):
        if c in labels:
            labels[c] = f"{t(c)} ({symbol})"
    st.dataframe(df.rename(columns=labels), width="stretch", hide_index=True)
    return df.rename(columns=labels)


def pick_device():
    return st.selectbox(
        t("select"),
        list(inventory),
        format_func=lambda i: f"{i} - {inventory[i]['name']} ({color_name(inventory[i]['color'])})",
    )


# ---------------------------------------------------------------- Pages
if page == "dashboard":
    c1, c2 = st.columns(2)
    c1.metric(t("skus"), len(inventory))
    c2.metric(t("units"), sum(d["quantity"] for d in inventory.values()))
    c3, c4 = st.columns(2)
    c3.metric(t("value"), money(sum(d["quantity"] * d["price"] for d in inventory.values())))
    low = {i: d for i, d in inventory.items() if is_low(d)}
    c4.metric(t("alerts"), len(low))

    if low:
        st.warning(t("low_msg"))
        show_table(pd.DataFrame([{
            "id": i,
            "model": d["name"],
            "color": color_name(d["color"]),
            "qty": d["quantity"],
            "reorder": d["reorder_level"],
            "suggested": max(d["reorder_level"] * 2 - d["quantity"], 1),
        } for i, d in low.items()]))
    else:
        st.success(t("all_ok"))

elif page == "inventory":
    df = build_table()
    s1, s2, s3 = st.columns([2, 1, 1])
    query = s1.text_input(t("search")).strip().lower()
    cat = s2.selectbox(t("category"), ["all", *CATEGORIES],
                       format_func=lambda c: t("all") if c == "all" else category_name(c))
    status = s3.selectbox(t("status"), ["all", "in", "low"], format_func=t)

    if query:
        # يبحث باللون بالعربي والإنجليزي
        ids = [
            i for i, d in inventory.items()
            if query in f"{i} {d['name']} {d['color']} {COLORS.get(d['color'], '')}".lower()
        ]
        df = df[df["id"].isin(ids)]
    if cat != "all":
        df = df[df["category"] == category_name(cat)]
    if status != "all":
        df = df[df["status"] == t(status)]

    shown = show_table(df)
    if not df.empty:
        st.download_button(
            t("download"),
            shown.to_csv(index=False).encode("utf-8-sig"),  # ليظهر العربي صح في Excel
            file_name=f"inventory_{currency}.csv",
            mime="text/csv",
        )

elif page == "add":
    with st.form("add_form", clear_on_submit=True):
        left, right = st.columns(2)
        with left:
            new_id = int(st.number_input(t("item_id"), min_value=1, step=1,
                                         value=max(inventory, default=100) + 1))
            new_cat = st.selectbox(t("category"), list(CATEGORIES), format_func=category_name)
            new_name = st.text_input(t("model_name")).strip()
            new_color = st.selectbox(t("color"), list(COLORS), format_func=color_name)
        with right:
            new_qty = int(st.number_input(t("qty"), min_value=0, step=1, value=5))
            new_price = st.number_input(f"{t('price')} ({symbol})", min_value=0.0, step=10.0,
                                        value=round(1149 * rate, 2))
            new_reorder = int(st.number_input(t("reorder"), min_value=0, step=1, value=4))

        if st.form_submit_button(t("add_btn")):
            if not new_name:
                st.error(t("no_name"))
            elif new_id in inventory:
                st.error(t("dup_id"))
            else:
                inventory[new_id] = {
                    "name": new_name, "category": new_cat, "color": new_color,
                    "quantity": new_qty, "price": new_price / rate, "reorder_level": new_reorder,
                }
                save_and_rerun("added")

elif not inventory:
    st.info(t("empty"))

elif page == "stock":
    item = inventory[pick_device()]
    st.metric(t("qty"), item["quantity"])
    amount = int(st.number_input(t("amount"), min_value=1, step=1))
    b1, b2 = st.columns(2)
    if b1.button(t("sell"), width="stretch"):
        if amount > item["quantity"]:
            st.error(t("not_enough"))
        else:
            item["quantity"] -= amount
            save_and_rerun("stock_done")
    if b2.button(t("restock"), width="stretch"):
        item["quantity"] += amount
        save_and_rerun("stock_done")

elif page == "edit":
    item_id = pick_device()
    item = inventory[item_id]
    shown_price = round(item["price"] * rate, 2)

    with st.form(f"edit_{item_id}_{currency}"):
        name = st.text_input(t("model_name"), value=item["name"]).strip()
        color_list = list(COLORS)
        color = st.selectbox(t("color"), color_list, format_func=color_name,
                             index=color_list.index(item["color"]) if item["color"] in color_list else 0)
        qty = int(st.number_input(t("qty"), min_value=0, step=1, value=item["quantity"]))
        price = st.number_input(f"{t('price')} ({symbol})", min_value=0.0, step=10.0, value=shown_price)
        reorder = int(st.number_input(t("reorder"), min_value=0, step=1, value=item["reorder_level"]))

        if st.form_submit_button(t("save")):
            if not name:
                st.error(t("no_name"))
            else:
                # لا تغيّر السعر الأصلي إذا لم يعدّله المستخدم (تجنّب فروق التقريب)
                new_price = item["price"] if abs(price - shown_price) < 0.001 else price / rate
                item.update(name=name, color=color, quantity=qty, price=new_price, reorder_level=reorder)
                save_and_rerun("saved")

    sure = st.checkbox(t("confirm"), key=f"sure_{item_id}")
    if st.button(t("delete"), disabled=not sure):
        inventory.pop(item_id)
        save_and_rerun("deleted")

elif page == "charts":
    df = build_table()
    df["device"] = df["model"] + " (" + df["color"] + ")"
    st.subheader(t("chart_qty"))
    st.bar_chart(
        df.set_index("device")[["qty", "reorder"]].rename(columns={"qty": t("qty"), "reorder": t("reorder")}),
        color=["#0F4C5C", "#D97706"],
        stack=False,
    )
    st.subheader(f"{t('chart_value')} ({symbol})")
    st.bar_chart(df.groupby("category")["total"].sum(), color="#0F766E")
