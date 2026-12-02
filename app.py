import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="نظام إدارة المخزون الذكي",
    page_icon="📦",
    layout="wide",
)

# تنسيق ألوان وبطاقات متناسقة دون كسر العناصر الداخلية
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');

    .stApp {
        font-family: 'Cairo', sans-serif;
    }

    .hero-box {
        background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 100%);
        border: 1px solid #3b82f6;
        padding: 20px 24px;
        border-radius: 14px;
        color: #f8fafc;
        margin-bottom: 18px;
    }
    .hero-box h2 {
        margin: 0 0 6px 0;
        color: #ffffff;
        font-weight: 700;
    }
    .hero-box p {
        margin: 0;
        color: #dbeafe;
        font-size: 0.95rem;
    }

    div[data-testid="stMetric"] {
        background-color: #111827;
        border: 1px solid #1f2937;
        border-top: 3px solid #3b82f6;
        padding: 14px 16px;
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-box">
        <h2>📦 نظام إدارة المخزون الذكي</h2>
        <p>Smart Inventory Management System — متابعة الأصناف، القيمة المالية، وتنبيهات إعادة الطلب</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# البيانات الافتراضية
if "inventory" not in st.session_state:
    st.session_state.inventory = {
        101: {
            "name": "شاشة عرض 24 بوصة",
            "category": "شاشات",
            "quantity": 12,
            "price": 180.0,
            "reorder_level": 5,
        },
        102: {
            "name": "لوحة مفاتيح ميكانيكية",
            "category": "ملحقات",
            "quantity": 4,
            "price": 65.0,
            "reorder_level": 5,
        },
        103: {
            "name": "فأرة لاسلكية",
            "category": "ملحقات",
            "quantity": 2,
            "price": 25.0,
            "reorder_level": 6,
        },
        104: {
            "name": "سماعة مكتبية",
            "category": "صوتيات",
            "quantity": 10,
            "price": 45.0,
            "reorder_level": 4,
        },
        105: {
            "name": "طابعة ليزر مكتبية",
            "category": "أجهزة",
            "quantity": 3,
            "price": 240.0,
            "reorder_level": 3,
        },
    }


def build_df(inv: dict) -> pd.DataFrame:
    rows = []
    for pid, d in inv.items():
        qty = d["quantity"]
        price = d["price"]
        reorder = d["reorder_level"]
        rows.append({
            "ID": pid,
            "الصنف": d["name"],
            "الفئة": d.get("category", "عام"),
            "الكمية": qty,
            "حد الطلب": reorder,
            "السعر": round(price, 2),
            "القيمة الإجمالية": round(qty * price, 2),
            "الحالة": "منخفض ⚠️" if qty <= reorder else "متوفر ✅",
        })
    cols = ["ID", "الصنف", "الفئة", "الكمية", "حد الطلب", "السعر", "القيمة الإجمالية", "الحالة"]
    return pd.DataFrame(rows, columns=cols) if rows else pd.DataFrame(columns=cols)


def total_inventory_value(inv: dict) -> float:
    return sum(item["quantity"] * item["price"] for item in inv.values())


def low_stock_list(inv: dict) -> list:
    alerts = []
    for pid, item in inv.items():
        if item["quantity"] <= item["reorder_level"]:
            suggested = max((item["reorder_level"] * 2) - item["quantity"], 1)
            alerts.append({
                "ID": pid,
                "الصنف": item["name"],
                "الكمية الحالية": item["quantity"],
                "حد إعادة الطلب": item["reorder_level"],
                "كمية التوريد المقترحة": suggested,
            })
    return alerts


df = build_df(st.session_state.inventory)
inv_value = total_inventory_value(st.session_state.inventory)
alerts = low_stock_list(st.session_state.inventory)
total_units = int(df["الكمية"].sum()) if not df.empty else 0

# المؤشرات الرئيسية
m1, m2, m3, m4 = st.columns(4)
m1.metric("عدد الأصناف", len(st.session_state.inventory))
m2.metric("إجمالي القطع", total_units)
m3.metric("قيمة المخزون", f"{inv_value:,.2f}")
m4.metric("تنبيهات النقص", len(alerts))

st.write("")

# تنبيهات الأصناف المنخفضة
if alerts:
    st.warning(f"⚠️ يوجد {len(alerts)} صنف وصل إلى حد إعادة الطلب أو أقل:")
    st.dataframe(pd.DataFrame(alerts), use_container_width=True, hide_index=True)
else:
    st.success("✅ جميع الأصناف متوفرة بكميات آمنة.")

st.divider()

# التبويبات الرئيسية
tab_view, tab_add, tab_edit, tab_charts = st.tabs([
    "📋 جدول المخزون",
    "➕ إضافة صنف",
    "✏️ تعديل / حذف",
    "📊 الرسوم البيانية",
])

with tab_view:
    c_search, c_status = st.columns([2, 1])
    with c_search:
        query = st.text_input("بحث بالاسم أو الفئة أو ID").strip().lower()
    with c_status:
        status_opt = st.selectbox("الحالة", ["الكل", "متوفر ✅", "منخفض ⚠️"])

    view_df = df.copy()
    if query and not view_df.empty:
        mask = (
            view_df["الصنف"].str.lower().str.contains(query, na=False)
            | view_df["الفئة"].str.lower().str.contains(query, na=False)
            | view_df["ID"].astype(str).str.contains(query, na=False)
        )
        view_df = view_df[mask]

    if status_opt != "الكل" and not view_df.empty:
        view_df = view_df[view_df["الحالة"] == status_opt]

    st.dataframe(view_df, use_container_width=True, hide_index=True)

    if not view_df.empty:
        csv_file = view_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "⬇️ تحميل تقرير CSV",
            data=csv_file,
            file_name="inventory_report.csv",
            mime="text/csv",
        )

with tab_add:
    with st.form("add_form", clear_on_submit=True):
        f1, f2 = st.columns(2)
        with f1:
            new_id = st.number_input("الرقم التعريفي (ID)", min_value=1, step=1)
            new_name = st.text_input("اسم الصنف").strip()
            new_cat = st.selectbox("الفئة", ["أجهزة", "شاشات", "ملحقات", "صوتيات", "أخرى"])
        with f2:
            new_qty = st.number_input("الكمية المتوفرة", min_value=0, step=1, value=5)
            new_price = st.number_input("سعر الوحدة", min_value=0.0, step=1.0, value=25.0)
            new_reorder = st.number_input("حد إعادة الطلب", min_value=0, step=1, value=4)

        if st.form_submit_button("إضافة إلى المخزون"):
            if not new_name:
                st.error("يرجى إدخال اسم الصنف.")
            elif int(new_id) in st.session_state.inventory:
                st.error("الرقم التعريفي مستخدم مسبقاً.")
            else:
                st.session_state.inventory[int(new_id)] = {
                    "name": new_name,
                    "category": new_cat,
                    "quantity": int(new_qty),
                    "price": float(new_price),
                    "reorder_level": int(new_reorder),
                }
                st.success(f"تمت إضافة ({new_name}) بنجاح.")
                st.rerun()

with tab_edit:
    if not st.session_state.inventory:
        st.info("لا توجد أصناف حالياً.")
    else:
        item_map = {f"{k} - {v['name']}": k for k, v in st.session_state.inventory.items()}
        chosen_label = st.selectbox("اختر الصنف", list(item_map.keys()))
        chosen_id = item_map[chosen_label]
        cur = st.session_state.inventory[chosen_id]

        with st.form("edit_form"):
            e1, e2, e3 = st.columns(3)
            with e1:
                upd_qty = st.number_input("الكمية الجديدة", min_value=0, step=1, value=int(cur["quantity"]))
            with e2:
                upd_price = st.number_input("السعر الجديد", min_value=0.0, step=1.0, value=float(cur["price"]))
            with e3:
                upd_reorder = st.number_input("حد الطلب الجديد", min_value=0, step=1, value=int(cur["reorder_level"]))

            if st.form_submit_button("حفظ التعديلات"):
                st.session_state.inventory[chosen_id]["quantity"] = int(upd_qty)
                st.session_state.inventory[chosen_id]["price"] = float(upd_price)
                st.session_state.inventory[chosen_id]["reorder_level"] = int(upd_reorder)
                st.success("تم تحديث بيانات الصنف.")
                st.rerun()

        if st.button("🗑️ حذف هذا الصنف"):
            deleted = st.session_state.inventory.pop(chosen_id)["name"]
            st.warning(f"تم حذف ({deleted}).")
            st.rerun()

with tab_charts:
    if df.empty:
        st.info("لا توجد بيانات للرسم البياني.")
    else:
        ch1, ch2 = st.columns(2)
        with ch1:
            st.caption("الكمية الحالية مقابل حد إعادة الطلب")
            st.bar_chart(df.set_index("الصنف")[["الكمية", "حد الطلب"]])
        with ch2:
            st.caption("قيمة المخزون حسب الفئة")
            st.bar_chart(df.groupby("الفئة")["القيمة الإجمالية"].sum())
