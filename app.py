import streamlit as st
import pandas as pd

# إعدادات الصفحة الرئيسية للتطبيق
st.set_page_config(
    page_title="نظام إدارة المخزون الذكي",
    page_icon="📦",
    layout="wide",
)

st.title("📦 نظام إدارة المخزون الذكي (Smart Inventory Management System)")
st.caption("تطبيق ويب تفاعلي مبني بلغة Python ومكتبة Streamlit")

# تهيئة البيانات الافتراضية داخل session_state للحفاظ على التعديلات أثناء الجلسة
if "inventory" not in st.session_state:
    st.session_state.inventory = {
        101: {
            "name": "شاشة عرض 24 بوصة",
            "quantity": 12,
            "price": 180.0,
            "reorder_level": 5,
        },
        102: {
            "name": "لوحة مفاتيح ميكانيكية",
            "quantity": 4,
            "price": 65.0,
            "reorder_level": 5,
        },
        103: {
            "name": "فأرة لاسلكية",
            "quantity": 2,
            "price": 25.0,
            "reorder_level": 6,
        },
        104: {
            "name": "سماعة مكتبية",
            "quantity": 10,
            "price": 45.0,
            "reorder_level": 4,
        },
    }


def build_inventory_dataframe(inventory_dict: dict) -> pd.DataFrame:
    """تحويل قاموس المخزون إلى جدول منسق يعرض قيمة كل صنف وحالته."""
    rows = []
    for item_id, details in inventory_dict.items():
        qty = details["quantity"]
        price = details["price"]
        reorder = details["reorder_level"]
        item_total_value = qty * price
        status = "منخفض ⚠️" if qty <= reorder else "متوفر ✅"

        rows.append({
            "الرقم التعريفي (ID)": item_id,
            "اسم الصنف": details["name"],
            "الكمية المتوفرة": qty,
            "سعر الوحدة": round(price, 2),
            "حد إعادة الطلب": reorder,
            "قيمة الصنف": round(item_total_value, 2),
            "حالة المخزون": status,
        })

    columns = [
        "الرقم التعريفي (ID)",
        "اسم الصنف",
        "الكمية المتوفرة",
        "سعر الوحدة",
        "حد إعادة الطلب",
        "قيمة الصنف",
        "حالة المخزون",
    ]

    if not rows:
        return pd.DataFrame(columns=columns)

    return pd.DataFrame(rows, columns=columns)


def calculate_total_inventory_value(inventory_dict: dict) -> float:
    """حساب القيمة الإجمالية لجميع المنتجات في المخزون."""
    return sum(
        item["quantity"] * item["price"] for item in inventory_dict.values()
    )


def get_low_stock_items(inventory_dict: dict) -> list:
    """استخراج الأصناف التي وصلت كميتها إلى حد إعادة الطلب أو أقل."""
    low_stock = []
    for item_id, item in inventory_dict.items():
        if item["quantity"] <= item["reorder_level"]:
            suggested_qty = max((item["reorder_level"] * 2) - item["quantity"], 1)
            low_stock.append({
                "id": item_id,
                "name": item["name"],
                "quantity": item["quantity"],
                "reorder_level": item["reorder_level"],
                "suggested_qty": suggested_qty,
            })
    return low_stock


# المؤشرات الرئيسية أعلى الصفحة
total_products = len(st.session_state.inventory)
total_value = calculate_total_inventory_value(st.session_state.inventory)
low_stock_items = get_low_stock_items(st.session_state.inventory)

col1, col2, col3 = st.columns(3)
col1.metric("عدد الأصناف المسجلة", total_products)
col2.metric("القيمة الإجمالية للمخزون", f"{total_value:,.2f}")
col3.metric("أصناف تحتاج إعادة طلب", len(low_stock_items))

st.divider()

# تنبيهات انخفاض المخزون
if low_stock_items:
    st.warning("🚨 تنبيه: توجد أصناف وصلت كميتها إلى حد إعادة الطلب أو أقل!")
    for item in low_stock_items:
        st.write(
            f"- **{item['name']}** (`ID: {item['id']}`) | "
            f"الكمية الحالية: **{item['quantity']}** | "
            f"حد إعادة الطلب: **{item['reorder_level']}** | "
            f"كمية التوريد المقترحة: **{item['suggested_qty']}**"
        )
else:
    st.success("✅ جميع الأصناف ضمن المستوى الآمن حالياً.")

st.divider()

# تبويبات العمليات الأساسية
tab_view, tab_add, tab_update = st.tabs([
    "📋 عرض المخزون والبحث",
    "➕ إضافة صنف جديد",
    "✏️ تحديث بيانات صنف",
])

# 1. تبويب عرض المخزون والبحث
with tab_view:
    st.subheader("جدول الأصناف الحالية")
    search_query = st.text_input("ابحث باسم الصنف أو رقمه التعريفي (ID)").strip().lower()

    df_all = build_inventory_dataframe(st.session_state.inventory)

    if search_query and not df_all.empty:
        mask = (
            df_all["اسم الصنف"].str.lower().str.contains(search_query, na=False)
            | df_all["الرقم التعريفي (ID)"].astype(str).str.contains(search_query, na=False)
        )
        df_filtered = df_all[mask]
    else:
        df_filtered = df_all

    st.dataframe(df_filtered, use_container_width=True, hide_index=True)

    # إتاحة تحميل الجدول كملف CSV
    if not df_filtered.empty:
        csv_data = df_filtered.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="⬇️ تحميل تقرير المخزون (CSV)",
            data=csv_data,
            file_name="inventory_report.csv",
            mime="text/csv",
        )

# 2. تبويب إضافة صنف جديد
with tab_add:
    st.subheader("إضافة منتج جديد إلى المخزون")
    with st.form("add_product_form", clear_on_submit=True):
        new_id = st.number_input("الرقم التعريفي (ID)", min_value=1, step=1)
        new_name = st.text_input("اسم الصنف").strip()
        new_qty = st.number_input("الكمية المتوفرة", min_value=0, step=1, value=1)
        new_price = st.number_input("سعر الوحدة", min_value=0.0, step=0.5, value=10.0)
        new_reorder = st.number_input("حد إعادة الطلب", min_value=0, step=1, value=5)

        submitted_add = st.form_submit_button("إضافة الصنف")

        if submitted_add:
            if not new_name:
                st.error("يرجى إدخال اسم الصنف.")
            elif int(new_id) in st.session_state.inventory:
                st.error("هذا الرقم التعريفي (ID) مستخدم مسبقاً. يرجى إدخال رقم آخر.")
            else:
                st.session_state.inventory[int(new_id)] = {
                    "name": new_name,
                    "quantity": int(new_qty),
                    "price": float(new_price),
                    "reorder_level": int(new_reorder),
                }
                st.success(f"تمت إضافة الصنف **{new_name}** بنجاح!")
                st.rerun()

# 3. تبويب تحديث بيانات صنف موجود
with tab_update:
    st.subheader("تعديل كمية أو سعر أو حد طلب صنف موجود")
    if not st.session_state.inventory:
        st.info("لا توجد أصناف لتحديثها حالياً.")
    else:
        options_map = {
            f"{item_id} - {details['name']}": item_id
            for item_id, details in st.session_state.inventory.items()
        }
        selected_option = st.selectbox("اختر الصنف المراد تعديله", options=list(options_map.keys()))
        selected_id = options_map[selected_option]
        current_data = st.session_state.inventory[selected_id]

        with st.form("update_product_form"):
            updated_qty = st.number_input(
                "الكمية الجديدة",
                min_value=0,
                step=1,
                value=int(current_data["quantity"]),
            )
            updated_price = st.number_input(
                "سعر الوحدة الجديد",
                min_value=0.0,
                step=0.5,
                value=float(current_data["price"]),
            )
            updated_reorder = st.number_input(
                "حد إعادة الطلب الجديد",
                min_value=0,
                step=1,
                value=int(current_data["reorder_level"]),
            )

            submitted_update = st.form_submit_button("حفظ التعديلات")

            if submitted_update:
                st.session_state.inventory[selected_id]["quantity"] = int(updated_qty)
                st.session_state.inventory[selected_id]["price"] = float(updated_price)
                st.session_state.inventory[selected_id]["reorder_level"] = int(updated_reorder)
                st.success(f"تم تحديث بيانات الصنف **{current_data['name']}** بنجاح!")
                st.rerun()
