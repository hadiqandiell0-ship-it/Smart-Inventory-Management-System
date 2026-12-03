import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Smart Inventory Management System",
    page_icon="📦",
    layout="wide",
)

# Clean Teal & Soft Slate Light Theme Styling
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
        background-color: #F1F5F9;
        color: #0F172A;
    }

    .teal-hero {
        background: linear-gradient(135deg, #092027 0%, #0F4C5C 55%, #146C78 100%);
        border-radius: 16px;
        padding: 24px 28px;
        color: #FFFFFF;
        margin-bottom: 18px;
        box-shadow: 0 8px 20px rgba(15, 76, 92, 0.14);
    }
    .teal-hero .pill {
        display: inline-block;
        background-color: rgba(255, 255, 255, 0.14);
        color: #E2F1F5;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 10px;
    }
    .teal-hero h1 {
        margin: 0;
        font-size: 1.8rem;
        font-weight: 700;
        color: #FFFFFF;
    }
    .teal-hero p {
        margin: 8px 0 0 0;
        color: #D6EBF0;
        font-size: 0.95rem;
        line-height: 1.5;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stMetric"] label {
        color: #475569 !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #0F4C5C !important;
        font-weight: 700 !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #E2E8F0;
        padding: 6px;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
        color: #334155;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0F4C5C !important;
        color: #FFFFFF !important;
    }

    .stButton > button, .stDownloadButton > button, button[kind="formSubmit"] {
        background-color: #0F4C5C !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.55rem 1.1rem !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover, button[kind="formSubmit"]:hover {
        background-color: #093642 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="teal-hero">
        <span class="pill">iSYSTEM INVENTORY • 2026</span>
        <h1>Smart Inventory Management System</h1>
        <p>Track latest Apple devices (iPhone 18 Pro Series, M5 MacBooks & Apple Watch) by color, monitor valuation, and manage reorder alerts.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

COLOR_OPTIONS = [
    "Burgundy",
    "Black",
    "Space Black",
    "Natural Titanium",
    "Silver",
    "Midnight",
    "Starlight",
]

CATEGORY_OPTIONS = ["iPhone", "MacBook", "Apple Watch"]

# Initialize inventory in session_state
if "inventory" not in st.session_state:
    st.session_state.inventory = {
        101: {
            "name": "iPhone 18 Pro Max",
            "category": "iPhone",
            "color": "Burgundy",
            "quantity": 9,
            "price": 1299.0,
            "reorder_level": 5,
        },
        102: {
            "name": "iPhone 18 Pro Max",
            "category": "iPhone",
            "color": "Black",
            "quantity": 3,
            "price": 1299.0,
            "reorder_level": 5,
        },
        103: {
            "name": "iPhone 18 Pro",
            "category": "iPhone",
            "color": "Burgundy",
            "quantity": 11,
            "price": 1149.0,
            "reorder_level": 5,
        },
        104: {
            "name": "iPhone 18 Pro",
            "category": "iPhone",
            "color": "Black",
            "quantity": 4,
            "price": 1149.0,
            "reorder_level": 5,
        },
        105: {
            "name": "MacBook Pro 16\" (M5 Max)",
            "category": "MacBook",
            "color": "Space Black",
            "quantity": 6,
            "price": 2499.0,
            "reorder_level": 3,
        },
        106: {
            "name": "Apple Watch Series 12",
            "category": "Apple Watch",
            "color": "Black",
            "quantity": 2,
            "price": 429.0,
            "reorder_level": 4,
        },
    }

rows = []
low_stock = []
total_value = 0.0
total_units = 0

for item_id, details in st.session_state.inventory.items():
    qty = int(details["quantity"])
    price = float(details["price"])
    reorder = int(details["reorder_level"])
    item_total = qty * price

    total_value += item_total
    total_units += qty

    if qty <= reorder:
        status = "Low Stock"
        suggested_order = (reorder * 2) - qty
        if suggested_order < 1:
            suggested_order = 1
        low_stock.append({
            "ID": item_id,
            "Model": details["name"],
            "Color": details["color"],
            "Current Quantity": qty,
            "Reorder Level": reorder,
            "Suggested Restock": suggested_order,
        })
    else:
        status = "In Stock"

    rows.append({
        "ID": item_id,
        "Model": details["name"],
        "Category": details["category"],
        "Color": details["color"],
        "Quantity": qty,
        "Reorder Level": reorder,
        "Unit Price": round(price, 2),
        "Total Value": round(item_total, 2),
        "Status": status,
    })

columns = [
    "ID",
    "Model",
    "Category",
    "Color",
    "Quantity",
    "Reorder Level",
    "Unit Price",
    "Total Value",
    "Status",
]
df = pd.DataFrame(rows, columns=columns) if len(rows) > 0 else pd.DataFrame(columns=columns)

# Summary KPIs
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total SKUs", len(st.session_state.inventory))
col2.metric("Total Units", total_units)
col3.metric("Inventory Value", f"${total_value:,.2f}")
col4.metric("Low Stock Alerts", len(low_stock))

st.write("")

# Low stock alerts
if len(low_stock) > 0:
    st.warning(f"{len(low_stock)} item(s) reached or fell below the reorder level:")
    st.dataframe(pd.DataFrame(low_stock), use_container_width=True, hide_index=True)
else:
    st.success("All Apple devices are above their reorder level.")

st.write("")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "Inventory Table",
    "Add Device",
    "Update / Delete",
    "Charts",
])

with tab1:
    st.subheader("iSystem Stock Overview")
    search_col, cat_col, status_col = st.columns([2, 1, 1])

    with search_col:
        search_query = st.text_input("Search by ID, Model, or Color").strip().lower()
    with cat_col:
        cat_filter = st.selectbox("Category", ["All"] + CATEGORY_OPTIONS)
    with status_col:
        status_filter = st.selectbox("Status", ["All", "In Stock", "Low Stock"])

    filtered_df = df.copy()
    if search_query != "" and not filtered_df.empty:
        mask = (
            filtered_df["Model"].str.lower().str.contains(search_query, na=False)
            | filtered_df["Color"].str.lower().str.contains(search_query, na=False)
            | filtered_df["ID"].astype(str).str.contains(search_query, na=False)
        )
        filtered_df = filtered_df[mask]

    if cat_filter != "All" and not filtered_df.empty:
        filtered_df = filtered_df[filtered_df["Category"] == cat_filter]

    if status_filter != "All" and not filtered_df.empty:
        filtered_df = filtered_df[filtered_df["Status"] == status_filter]

    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    if not filtered_df.empty:
        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download CSV Report",
            data=csv_bytes,
            file_name="isystem_inventory_report.csv",
            mime="text/csv",
        )

with tab2:
    st.subheader("Add New Apple Device")
    with st.form("add_device_form", clear_on_submit=True):
        left_col, right_col = st.columns(2)

        with left_col:
            new_id = int(st.number_input("Item ID", min_value=1, step=1))
            new_category = st.selectbox("Category", CATEGORY_OPTIONS)
            new_name = st.text_input("Model Name (e.g., iPhone 18 Pro, Apple Watch Ultra 3)").strip()
            new_color = st.selectbox("Color", COLOR_OPTIONS)

        with right_col:
            new_quantity = int(st.number_input("Quantity", min_value=0, step=1, value=5))
            new_price = float(st.number_input("Unit Price ($)", min_value=0.0, step=10.0, value=1149.0))
            new_reorder = int(st.number_input("Reorder Level", min_value=0, step=1, value=4))

        submitted = st.form_submit_button("Add Device")
        if submitted:
            if new_name == "":
                st.error("Please enter a device model name.")
            elif new_id in st.session_state.inventory:
                st.error("Item ID already exists. Please enter a unique ID.")
            else:
                st.session_state.inventory[new_id] = {
                    "name": new_name,
                    "category": new_category,
                    "color": new_color,
                    "quantity": new_quantity,
                    "price": new_price,
                    "reorder_level": new_reorder,
                }
                st.success(f"Added '{new_name} ({new_color})' to inventory.")
                st.rerun()

with tab3:
    st.subheader("Update or Delete Existing Device")
    if len(st.session_state.inventory) == 0:
        st.info("No devices available in inventory.")
    else:
        item_options = {}
        for item_id, details in st.session_state.inventory.items():
            label = f"{item_id} - {details['name']} ({details['color']})"
            item_options[label] = item_id

        selected_label = st.selectbox("Select Device", list(item_options.keys()))
        selected_id = item_options[selected_label]
        current_item = st.session_state.inventory[selected_id]

        with st.form("update_device_form"):
            u1, u2, u3, u4 = st.columns(4)
            with u1:
                current_color = current_item["color"]
                color_idx = COLOR_OPTIONS.index(current_color) if current_color in COLOR_OPTIONS else 0
                updated_color = st.selectbox("Color", COLOR_OPTIONS, index=color_idx)
            with u2:
                updated_qty = int(
                    st.number_input("Quantity", min_value=0, step=1, value=int(current_item["quantity"]))
                )
            with u3:
                updated_price = float(
                    st.number_input("Unit Price ($)", min_value=0.0, step=10.0, value=float(current_item["price"]))
                )
            with u4:
                updated_reorder = int(
                    st.number_input("Reorder Level", min_value=0, step=1, value=int(current_item["reorder_level"]))
                )

            if st.form_submit_button("Update Device"):
                st.session_state.inventory[selected_id]["color"] = updated_color
                st.session_state.inventory[selected_id]["quantity"] = updated_qty
                st.session_state.inventory[selected_id]["price"] = updated_price
                st.session_state.inventory[selected_id]["reorder_level"] = updated_reorder
                st.success(f"Updated '{current_item['name']}' successfully.")
                st.rerun()

        if st.button("Delete Device"):
            removed_item = st.session_state.inventory.pop(selected_id)
            st.warning(f"Deleted '{removed_item['name']} ({removed_item['color']})' from inventory.")
            st.rerun()

with tab4:
    st.subheader("Visual Analytics")
    if df.empty:
        st.info("Add devices to view charts.")
    else:
        chart_df = df.copy()
        chart_df["Device"] = chart_df["Model"] + " (" + chart_df["Color"] + ")"

        chart_left, chart_right = st.columns(2)
        with chart_left:
            st.write("**Quantity vs. Reorder Level by Device**")
            st.bar_chart(chart_df.set_index("Device")[["Quantity", "Reorder Level"]], color=["#0F4C5C", "#D97706"])
        with chart_right:
            st.write("**Total Value by Category ($)**")
            st.bar_chart(chart_df.groupby("Category")["Total Value"].sum(), color="#0F766E")
