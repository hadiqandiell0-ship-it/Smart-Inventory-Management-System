import streamlit as st
import pandas as pd

# إعدادات الصفحة الأساسية
st.set_page_config(
    page_title="نظام إدارة المخزون الذكي",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# تحسين التنسيق البصري ودعم اتجاه اللغة العربية (RTL)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif;
        direction: rtl;
        text-align: right;
    }

    /* تنسيق بطاقات المؤشرات */
    div[data-testid="stMetric"] {
        background-color: #1e2530;
        border: 1px solid #2e3748;
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.15);
    }

    div[data-testid="stMetric"] label {
        font-size: 0.95rem !important;
        color: #a0aec0 !important;
    }

    /* تحسين شكل العناوين */
    .main-header {
        background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
        padding: 22px 26px;
        border-radius: 14px;
        color: white;
        margin-bottom: 20px;
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.8rem;
        color: white;
    }
    .main-header p {
        margin: 6px 0 0 0;
        font-size: 0.95rem;
        opacity: 0.9;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ترويسة عصرية للتطبيق
st.markdown(
    """
    <div class="main-header">
        <h1>📦 نظام إدارة المخزون الذكي</h1>
        <p>Smart Inventory Management System — لوحة متابعة المخزون، التقييم المالي، وتنبيهات إعادة الطلب</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# تهيئة بيانات المخزون الافتراضية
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


def build_inventory_dataframe(inventory_dict: dict) -> pd.DataFrame:
    """تحويل قاموس المخزون إلى جدول DataFrame منسق."""
    rows = []
    for item_id, details in inventory_dict.items():
        qty = details["quantity"]
        price = details["price"]
        reorder = details["reorder_level"]
        total_val = qty * price
        status = "منخفض ⚠️" if qty <= reorder else "متوفر ✅"

        rows.append({
            "الرقم التعريفي": item_id,
            "اسم الصنف": details["name"],
            "الفئة": details.get("category", "عام"),
            "الكمية المتوفرة": qty,
            "حد إعادة الطلب": reorder,
            "سعر الوحدة": round(price, 2),
            "إجمالي القيمة": round(total_val, 2),
            "الحالة": status,
        })

    columns = [
        "الرقم التعريفي",
        "اسم الصنف",
        "الفئة",
        "الكمية المتوفرة",
        "حد إعادة الطلب",
        "سعر الوحدة",
        "إجمالي القيمة",
        "الحالة",
    ]
    return pd.DataFrame(rows, columns=columns) if rows else pd.DataFrame(columns=columns)


def calculate_total_value(inventory_dict: dict) -> float:
    """حساب القيمة المالية الإجمالية للمخزون."""
    return sum(item["quantity"] * item["price"] for item in inventory_dict.values())


def get_low_stock_items(inventory_dict: dict) -> list:
    """استخراج الأصناف التي وصلت إلى حد إعادة الطلب أو أقل."""
    low_items = []
    for item_id, item in inventory_dict.items():
        if item["quantity"] <= item["reorder_level"]:
            suggested = max((item["reorder_level"] * 2) - item["quantity"], 1)
            low_items.append({
                "id": item_id,
                "name": item["name"],
                "quantity": item["quantity"],
                "reorder_level": item["reorder_level"],
                "suggested": suggested,
            })
    return low_items


# ================= الشريط الجانبي لإدارة العمليات =================
with st.sidebar:
    st.header("⚙️ لوحة التحكم السريعة")
    action_mode = st.radio(
        "اختر العملية:",
        ["➕ إضافة صنف جديد", "✏️ تحديث صنف موجود", "🗑️ حذف صنف"],
    )

    st.divider()

    # 1. إضافة صنف جديد
    if action_mode == "➕ إضافة صنف جديد":
        st.subheader("إضافة منتج للمخزون")
        with st.form("sidebar_add_form", clear_on_submit=True):
            new_id = st.number_input("الرقم التعريفي (ID)", min_value=1, step=1)
            new_name = st.text_input("اسم الصنف").strip()
            new_cat = st.selectbox("الفئة", ["أجهزة", "شاشات", "ملحقات", "صوتيات", "أخرى"])
            new_qty = st.number_input("الكمية المتوفرة", min_value=0, step=1, value=5)
            new_price = st.number_input("سعر الوحدة", min_value=0.0, step=1.0, value=20.0)
            new_reorder = st.number_input("حد إعادة الطلب", min_value=0, step=1, value=3)

            if st.form_submit_button("حفظ الصنف الجديد", use_container_width=True):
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
                    st.success(f"تمت إضافة ({new_name}) بنجاح!")
                    st.rerun()

    # 2. تحديث صنف موجود
    elif action_mode == "✏️ تحديث صنف موجود":
        st.subheader("تعديل بيانات منتج")
        if not st.session_state.inventory:
            st.info("المخزون فارغ حالياً.")
        else:
            items_map = {
                f"{k} - {v['name']}": k for k, v in st.session_state.inventory.items()
            }
            selected_label = st.selectbox("اختر الصنف", list(items_map.keys()))
            sel_id = items_map[selected_label]
            item_data = st.session_state.inventory[sel_id]

            with st.form("sidebar_update_form"):
                upd_qty = st.number_input(
                    "الكمية الحالية", min_value=0, step=1, value=int(item_data["quantity"])
                )
                upd_price = st.number_input(
                    "سعر الوحدة", min_value=0.0, step=1.0, value=float(item_data["price"])
                )
                upd_reorder = st.number_input(
                    "حد إعادة الطلب", min_value=0, step=1, value=int(item_data["reorder_level"])
                )

                if st.form_submit_button("تحديث البيانات", use_container_width=True):
                    st.session_state.inventory[sel_id]["quantity"] = int(upd_qty)
                    st.session_state.inventory[sel_id]["price"] = float(upd_price)
                    st.session_state.inventory[sel_id]["reorder_level"] = int(upd_reorder)
                    st.success("تم تحديث الصنف بنجاح!")
                    st.rerun()

    # 3. حذف صنف
    elif action_mode == "🗑️ حذف صنف":
        st.subheader("إزالة منتج من المخزون")
        if not st.session_state.inventory:
            st.info("لا توجد أصناف لحذفها.")
        else:
            del_map = {
                f"{k} - {v['name']}": k for k, v in st.session_state.inventory.items()
            }
            del_label = st.selectbox("اختر الصنف للحذف", list(del_map.keys()))
            del_id = del_map[del_label]

            if st.button("تأكيد الحذف النهائي", type="primary", use_container_width=True):
                removed_name = st.session_state.inventory.pop(del_id)["name"]
                st.warning(f"تم حذف ({removed_name}) من المخزون.")
                st.rerun()

# ================= المحتوى الرئيسي للوحة التحكم =================
df_inventory = build_inventory_dataframe(st.session_state.inventory)
total_items = len(st.session_state.inventory)
total_units = int(df_inventory["الكمية المتوفرة"].sum()) if not df_inventory.empty else 0
total_val = calculate_total_value(st.session_state.inventory)
low_items = get_low_stock_items(st.session_state.inventory)

# بطاقات الإحصائيات الأربعة
c1, c2, c3, c4 = st.columns(4)
c1.metric("إجمالي الأصناف", f"{total_items} صنف")
c2.metric("إجمالي القطع بالمخزن", f"{total_units} قطعة")
c3.metric("القيمة الإجمالية للمخزون", f"{total_val:,.2f}")
c4.metric("تنبيهات إعادة الطلب", f"{len(low_items)} أصناف")

st.write("")

# قسم التنبيهات الذكية
with st.expander(f"🚨 مركز تنبيهات المخزون المنخفض ({len(low_items)})", expanded=bool(low_items)):
    if low_items:
        alert_df = pd.DataFrame(low_items).rename(
            columns={
                "id": "الرقم التعريفي",
                "name": "اسم الصنف",
                "quantity": "الكمية الحالية",
                "reorder_level": "حد إعادة الطلب",
                "suggested": "كمية التوريد المقترحة",
            }
        )
        st.dataframe(alert_df, use_container_width=True, hide_index=True)
    else:
        st.success("✅ ممتاز! جميع الأصناف فوق حد إعادة الطلب حالياً.")

st.divider()

# تقسيم العرض إلى تبويبين: الجدول التفصيلي + التحليل البصري
tab_table, tab_charts = st.tabs(["📋 سجل المخزون التفصيلي", "📊 التحليل والرسوم البيانية"])

with tab_table:
    col_search, col_filter = st.columns([2, 1])
    with col_search:
        search_txt = st.text_input("🔍 ابحث باسم الصنف، الفئة، أو الرقم التعريفي:").strip().lower()
    with col_filter:
        status_filter = st.selectbox("تصفية حسب الحالة:", ["الكل", "منخفض ⚠️", "متوفر ✅"])

    filtered_df = df_inventory.copy()

    if search_txt and not filtered_df.empty:
        mask = (
            filtered_df["اسم الصنف"].str.lower().str.contains(search_txt, na=False)
            | filtered_df["الفئة"].str.lower().str.contains(search_txt, na=False)
            | filtered_df["الرقم التعريفي"].astype(str).str.contains(search_txt, na=False)
        )
        filtered_df = filtered_df[mask]

    if status_filter != "الكل" and not filtered_df.empty:
        filtered_df = filtered_df[filtered_df["الحالة"] == status_filter]

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "سعر الوحدة": st.column_config.NumberColumn(format="%.2f"),
            "إجمالي القيمة": st.column_config.NumberColumn(format="%.2f"),
            "الكمية المتوفرة": st.column_config.ProgressColumn(
                "الكمية المتوفرة",
                min_value=0,
                max_value=max(int(df_inventory["الكمية المتوفرة"].max()), 20) if not df_inventory.empty else 20,
                format="%d",
            ),
        },
    )

    if not filtered_df.empty:
        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="📥 تصدير الجدول الحالي (CSV)",
            data=csv_bytes,
            file_name="smart_inventory_report.csv",
            mime="text/csv",
        )

with tab_charts:
    if df_inventory.empty:
        st.info("أضف أصنافاً لعرض الرسوم البيانية.")
    else:
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.subheader("مقارنة الكمية المتوفرة مع حد إعادة الطلب")
            chart_data = df_inventory.set_index("اسم الصنف")[["الكمية المتوفرة", "حد إعادة الطلب"]]
            st.bar_chart(chart_data)

        with chart_col2:
            st.subheader("توزيع قيمة المخزون حسب الفئة")
            cat_value = df_inventory.groupby("الفئة")["إجمالي القيمة"].sum()
            st.bar_chart(cat_value)
