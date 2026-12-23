import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Smart Inventory Management System",
    page_icon="📦",
    layout="wide",
)

DB_PATH = Path(__file__).with_name("inventory.db")

# ---------------------------------------------------------
# DESIGN / THEME
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
        background: #F4F6F9;
        color: #14243A;
    }

    [data-testid="stSidebar"] {
        background: #10233F;
    }
    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    .hero {
        background: linear-gradient(135deg, #0B1D33 0%, #102F50 60%, #24496F 100%);
        border-radius: 16px;
        padding: 25px 28px;
        color: #FFFFFF;
        margin-bottom: 20px;
        box-shadow: 0 8px 22px rgba(16, 35, 63, 0.13);
    }
    .hero .pill {
        display: inline-block;
        background: rgba(255,255,255,.13);
        color: #DCE8F4;
        font-size: .76rem;
        font-weight: 700;
        padding: 5px 12px;
        border-radius: 999px;
        margin-bottom: 10px;
        letter-spacing: .5px;
    }
    .hero h1 {
        margin: 0;
        font-size: 1.8rem;
        font-weight: 800;
        color: #FFFFFF;
    }
    .hero p {
        margin: 8px 0 0;
        color: #D6E1ED;
        font-size: .94rem;
        line-height: 1.55;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #DFE6EF;
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 2px 7px rgba(16,35,63,.04);
    }
    div[data-testid="stMetric"] label {
        color: #64748B !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #102F50 !important;
        font-weight: 800 !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 7px;
        background: #E7EDF4;
        padding: 6px;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 14px;
        color: #334155;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background: #102F50 !important;
        color: #FFFFFF !important;
    }

    .stButton > button,
    .stDownloadButton > button,
    button[kind="formSubmit"] {
        background: #102F50 !important;
        color: #FFFFFF !important;
        border: 0 !important;
        border-radius: 9px !important;
        font-weight: 650 !important;
        padding: .55rem 1.05rem !important;
    }
    .stButton > button:hover,
    .stDownloadButton > button:hover,
    button[kind="formSubmit"]:hover {
        background: #0B1D33 !important;
        color: #FFFFFF !important;
    }

    .about-card {
        background: #FFFFFF;
        border: 1px solid #DFE6EF;
        border-radius: 13px;
        padding: 20px 22px;
        margin: 10px 0;
        box-shadow: 0 2px 7px rgba(16,35,63,.035);
    }
    .about-card h3 {
        color: #102F50;
        margin-top: 0;
    }
    .about-card p, .about-card li {
        color: #475569;
        line-height: 1.7;
    }
    div[data-testid="stAlert"] {
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# DATABASE
# ---------------------------------------------------------
def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS inventory (
                item_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                color TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity >= 0),
                price REAL NOT NULL CHECK(price >= 0),
                currency TEXT NOT NULL DEFAULT 'USD',
                reorder_level INTEGER NOT NULL CHECK(reorder_level >= 0)
            )
            """
        )

        existing_count = connection.execute(
            "SELECT COUNT(*) FROM inventory"
        ).fetchone()[0]

        if existing_count == 0:
            sample_data = [
                (101, "iPhone 18 Pro Max", "iPhone", "Burgundy", 9, 1299.0, "USD", 5),
                (102, "iPhone 18 Pro Max", "iPhone", "Black", 3, 1299.0, "USD", 5),
                (103, "iPhone 18 Pro", "iPhone", "Burgundy", 11, 1149.0, "USD", 5),
                (104, "iPhone 18 Pro", "iPhone", "Black", 4, 1149.0, "USD", 5),
                (105, 'MacBook Pro 16" (M5 Max)', "MacBook", "Space Black", 6, 2499.0, "USD", 3),
                (106, "Apple Watch Series 12", "Apple Watch", "Black", 2, 429.0, "USD", 4),
            ]
            connection.executemany(
                """
                INSERT INTO inventory
                (item_id, name, category, color, quantity, price, currency, reorder_level)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                sample_data,
            )


def load_inventory():
    with get_connection() as connection:
        data = pd.read_sql_query(
            """
            SELECT item_id, name, category, color, quantity, price, currency, reorder_level
            FROM inventory
            ORDER BY item_id
            """,
            connection,
        )
    return data


def add_inventory_item(item):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO inventory
            (item_id, name, category, color, quantity, price, currency, reorder_level)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            item,
        )


def update_inventory_item(item_id, color, quantity, price, currency, reorder_level):
    with get_connection() as connection:
        connection.execute(
            """
            UPDATE inventory
            SET color = ?, quantity = ?, price = ?, currency = ?, reorder_level = ?
            WHERE item_id = ?
            """,
            (color, quantity, price, currency, reorder_level, item_id),
        )


def delete_inventory_item(item_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM inventory WHERE item_id = ?",
            (item_id,),
        )


initialize_database()

# ---------------------------------------------------------
# CONSTANTS AND DATA PREPARATION
# ---------------------------------------------------------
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
CURRENCY_OPTIONS = ["USD", "JOD"]

inventory_df = load_inventory()

if not inventory_df.empty:
    inventory_df["total_value"] = (
        inventory_df["quantity"] * inventory_df["price"]
    ).round(2)
    inventory_df["status"] = inventory_df.apply(
        lambda row: (
            "Out of Stock"
            if row["quantity"] == 0
            else "Low Stock"
            if row["quantity"] <= row["reorder_level"]
            else "In Stock"
        ),
        axis=1,
    )
else:
    inventory_df["total_value"] = pd.Series(dtype=float)
    inventory_df["status"] = pd.Series(dtype=str)

total_skus = len(inventory_df)
total_units = int(inventory_df["quantity"].sum()) if total_skus else 0
low_stock_df = inventory_df[
    (inventory_df["quantity"] > 0)
    & (inventory_df["quantity"] <= inventory_df["reorder_level"])
].copy()
out_of_stock_count = int((inventory_df["quantity"] == 0).sum()) if total_skus else 0

usd_value = (
    inventory_df.loc[inventory_df["currency"] == "USD", "total_value"].sum()
    if total_skus else 0
)
jod_value = (
    inventory_df.loc[inventory_df["currency"] == "JOD", "total_value"].sum()
    if total_skus else 0
)

# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <span class="pill">iSYSTEM INVENTORY • MANAGEMENT PLATFORM</span>
        <h1>Smart Inventory Management System</h1>
        <p>
            Track Apple devices by model, category and color, monitor stock levels,
            review inventory value, and manage reorder alerts in one place.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# SUMMARY METRICS
# ---------------------------------------------------------
metric1, metric2, metric3, metric4 = st.columns(4)
metric1.metric("Total SKUs", f"{total_skus:,}")
metric2.metric("Total Units", f"{total_units:,}")
metric3.metric("Low Stock Alerts", f"{len(low_stock_df):,}")
metric4.metric("Out of Stock", f"{out_of_stock_count:,}")

value_col1, value_col2 = st.columns(2)
value_col1.metric("Inventory Value (USD)", f"${usd_value:,.2f}")
value_col2.metric("Inventory Value (JOD)", f"{jod_value:,.3f}")

st.write("")

# ---------------------------------------------------------
# LOW STOCK ALERTS
# ---------------------------------------------------------
if not low_stock_df.empty:
    alert_df = low_stock_df[
        ["item_id", "name", "color", "quantity", "reorder_level"]
    ].copy()
    alert_df["suggested_restock"] = (
        (alert_df["reorder_level"] * 2 - alert_df["quantity"]).clip(lower=1)
    )
    alert_df.columns = [
        "ID",
        "Model",
        "Color",
        "Current Quantity",
        "Reorder Level",
        "Suggested Restock",
    ]
    st.warning(
        f"{len(low_stock_df)} product variant(s) have reached or fallen below the reorder level."
    )
    st.dataframe(alert_df, use_container_width=True, hide_index=True)
elif total_skus:
    st.success("All products are above their reorder levels.")
else:
    st.info("Your inventory is empty. Add a device to get started.")

st.write("")

# ---------------------------------------------------------
# NAVIGATION TABS
# ---------------------------------------------------------
tab_inventory, tab_add, tab_manage, tab_charts, tab_about = st.tabs(
    [
        "📋 Inventory Table",
        "➕ Add Device",
        "⚙️ Update / Delete",
        "📊 Charts",
        "ℹ️ About Project",
    ]
)

# ---------------------------------------------------------
# TAB 1: INVENTORY
# ---------------------------------------------------------
with tab_inventory:
    st.subheader("iSystem Stock Overview")

    search_col, category_col, status_col = st.columns([2, 1, 1])

    with search_col:
        search_query = st.text_input(
            "Search by ID, Model, or Color",
            placeholder="Type a model, color or item ID...",
        ).strip().lower()

    with category_col:
        category_filter = st.selectbox(
            "Category",
            ["All"] + CATEGORY_OPTIONS,
        )

    with status_col:
        status_filter = st.selectbox(
            "Stock Status",
            ["All", "In Stock", "Low Stock", "Out of Stock"],
        )

    filtered_df = inventory_df.copy()

    if search_query and not filtered_df.empty:
        search_mask = (
            filtered_df["name"].astype(str).str.lower().str.contains(search_query, na=False)
            | filtered_df["color"].astype(str).str.lower().str.contains(search_query, na=False)
            | filtered_df["item_id"].astype(str).str.contains(search_query, na=False)
        )
        filtered_df = filtered_df[search_mask]

    if category_filter != "All":
        filtered_df = filtered_df[
            filtered_df["category"] == category_filter
        ]

    if status_filter != "All":
        filtered_df = filtered_df[
            filtered_df["status"] == status_filter
        ]

    display_df = filtered_df.rename(
        columns={
            "item_id": "ID",
            "name": "Model",
            "category": "Category",
            "color": "Color",
            "quantity": "Quantity",
            "price": "Unit Price",
            "currency": "Currency",
            "reorder_level": "Reorder Level",
            "total_value": "Total Value",
            "status": "Status",
        }
    )

    st.dataframe(
        display_df[
            [
                "ID", "Model", "Category", "Color", "Quantity",
                "Reorder Level", "Unit Price", "Currency", "Total Value", "Status"
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

    if not filtered_df.empty:
        csv_data = display_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="⬇ Download CSV Report",
            data=csv_data,
            file_name="isystem_inventory_report.csv",
            mime="text/csv",
        )

# ---------------------------------------------------------
# TAB 2: ADD DEVICE
# ---------------------------------------------------------
with tab_add:
    st.subheader("Add New Apple Device")

    with st.form("add_device_form", clear_on_submit=True):
        left_col, right_col = st.columns(2)

        with left_col:
            new_id = st.number_input("Item ID", min_value=1, step=1)
            new_category = st.selectbox("Category", CATEGORY_OPTIONS)
            new_name = st.text_input(
                "Model Name",
                placeholder="e.g. iPhone Pro, MacBook Pro",
            ).strip()
            new_color = st.selectbox("Color", COLOR_OPTIONS)

        with right_col:
            new_quantity = st.number_input(
                "Quantity", min_value=0, step=1, value=5
            )
            new_price = st.number_input(
                "Unit Price", min_value=0.0, step=10.0, value=100.0
            )
            new_currency = st.selectbox("Currency", CURRENCY_OPTIONS)
            new_reorder = st.number_input(
                "Reorder Level", min_value=0, step=1, value=4
            )

        add_submitted = st.form_submit_button("Add Device")

        if add_submitted:
            if not new_name:
                st.error("Please enter a device model name.")
            elif int(new_id) in set(inventory_df["item_id"].tolist()):
                st.error("Item ID already exists. Please use a unique ID.")
            else:
                try:
                    add_inventory_item(
                        (
                            int(new_id),
                            new_name,
                            new_category,
                            new_color,
                            int(new_quantity),
                            float(new_price),
                            new_currency,
                            int(new_reorder),
                        )
                    )
                    st.success(
                        f"Added '{new_name} ({new_color})' to the inventory."
                    )
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("Could not add this device. The Item ID must be unique.")

# ---------------------------------------------------------
# TAB 3: UPDATE / DELETE
# ---------------------------------------------------------
with tab_manage:
    st.subheader("Update or Delete Existing Device")

    if inventory_df.empty:
        st.info("No devices are available in the inventory.")
    else:
        item_options = {
            f"{int(row.item_id)} - {row.name} ({row.color})": int(row.item_id)
            for row in inventory_df.itertuples()
        }

        selected_label = st.selectbox(
            "Select Device",
            list(item_options.keys()),
        )
        selected_id = item_options[selected_label]
        selected_item = inventory_df[
            inventory_df["item_id"] == selected_id
        ].iloc[0]

        with st.form("update_device_form"):
            update_col1, update_col2, update_col3 = st.columns(3)

            with update_col1:
                current_color = selected_item["color"]
                color_index = (
                    COLOR_OPTIONS.index(current_color)
                    if current_color in COLOR_OPTIONS
                    else 0
                )
                updated_color = st.selectbox(
                    "Color",
                    COLOR_OPTIONS,
                    index=color_index,
                )
                updated_quantity = st.number_input(
                    "Quantity",
                    min_value=0,
                    step=1,
                    value=int(selected_item["quantity"]),
                )

            with update_col2:
                updated_price = st.number_input(
                    "Unit Price",
                    min_value=0.0,
                    step=10.0,
                    value=float(selected_item["price"]),
                )
                currency_index = CURRENCY_OPTIONS.index(
                    selected_item["currency"]
                )
                updated_currency = st.selectbox(
                    "Currency",
                    CURRENCY_OPTIONS,
                    index=currency_index,
                )

            with update_col3:
                updated_reorder = st.number_input(
                    "Reorder Level",
                    min_value=0,
                    step=1,
                    value=int(selected_item["reorder_level"]),
                )

            update_submitted = st.form_submit_button("Update Device")

            if update_submitted:
                update_inventory_item(
                    selected_id,
                    updated_color,
                    int(updated_quantity),
                    float(updated_price),
                    updated_currency,
                    int(updated_reorder),
                )
                st.success("Device information updated successfully.")
                st.rerun()

        st.divider()
        st.warning(
            "Deleting a device permanently removes it from the inventory database."
        )
        confirm_delete = st.checkbox(
            f"I confirm that I want to delete {selected_item['name']} ({selected_item['color']})."
        )
        if st.button(
            "Delete Selected Device",
            type="secondary",
            disabled=not confirm_delete,
        ):
            delete_inventory_item(selected_id)
            st.success("Device deleted successfully.")
            st.rerun()

# ---------------------------------------------------------
# TAB 4: CHARTS
# ---------------------------------------------------------
with tab_charts:
    st.subheader("Visual Analytics")

    if inventory_df.empty:
        st.info("Add devices to view inventory charts.")
    else:
        chart_df = inventory_df.copy()
        chart_df["Device"] = (
            chart_df["name"].astype(str)
            + " ("
            + chart_df["color"].astype(str)
            + ")"
        )

        chart_left, chart_right = st.columns(2)

        with chart_left:
            st.write("**Quantity vs. Reorder Level by Device**")
            quantity_chart = chart_df.set_index("Device")[
                ["quantity", "reorder_level"]
            ].rename(
                columns={
                    "quantity": "Current Quantity",
                    "reorder_level": "Reorder Level",
                }
            )
            st.bar_chart(
                quantity_chart,
                color=["#183B60", "#D97706"],
            )

        with chart_right:
            st.write("**Inventory Value by Category and Currency**")
            value_chart = (
                chart_df.groupby(["category", "currency"])["total_value"]
                .sum()
                .unstack(fill_value=0)
            )
            st.bar_chart(
                value_chart,
                color=["#183B60", "#94A3B8"],
            )

# ---------------------------------------------------------
# TAB 5: ABOUT THE PROJECT
# ---------------------------------------------------------
with tab_about:
    st.subheader("About the Project")

    st.markdown(
        """
        <div class="about-card">
            <h3>📦 What is the Smart Inventory Management System?</h3>
            <p>
                The Smart Inventory Management System is a Python-based application
                designed to organize and monitor inventory in a simple and efficient way.
                It helps users manage Apple devices by model, category, color, quantity,
                price, and reorder level.
            </p>
            <p>
                The system provides a clear overview of available stock, highlights
                products that need restocking, calculates inventory value, and presents
                useful charts to support better inventory decisions.
            </p>
        </div>
        <div class="about-card">
            <h3>🎯 Main Objectives</h3>
            <ul>
                <li>Keep product and stock information organized in one place.</li>
                <li>Track quantities and identify low-stock products.</li>
                <li>Calculate inventory value using product prices.</li>
                <li>Support stock planning through reorder-level alerts.</li>
                <li>Present inventory information through tables and charts.</li>
                <li>Export inventory data for reporting and further analysis.</li>
            </ul>
        </div>
        <div class="about-card">
            <h3>🛠️ Technologies Used</h3>
            <ul>
                <li><b>Python:</b> Main programming language.</li>
                <li><b>Streamlit:</b> Interactive application interface.</li>
                <li><b>Pandas:</b> Data handling, filtering, and analysis.</li>
                <li><b>SQLite:</b> Local database for persistent inventory storage.</li>
            </ul>
        </div>
        <div class="about-card">
            <h3>📊 How the System Works</h3>
            <p>
                Users can view inventory records, add new devices, update existing
                quantities and prices, or delete records. The dashboard calculates
                stock indicators and inventory values from the saved database records.
                Data remains available after the application is closed and reopened.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.divider()
st.caption(
    "Smart Inventory Management System | Python • Streamlit • Pandas • SQLite"
)
