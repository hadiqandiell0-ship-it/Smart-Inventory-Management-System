import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Smart Inventory Management System",
    page_icon="📦",
    layout="wide",
)

st.title("📦 Smart Inventory Management System")
st.write("Track stock items, total inventory value, reorder alerts, and category performance.")

# Initialize inventory in session_state
if "inventory" not in st.session_state:
    st.session_state.inventory = {
        101: {
            "name": "24-Inch Monitor",
            "category": "Monitors",
            "quantity": 12,
            "price": 180.0,
            "reorder_level": 5,
        },
        102: {
            "name": "Mechanical Keyboard",
            "category": "Accessories",
            "quantity": 4,
            "price": 65.0,
            "reorder_level": 5,
        },
        103: {
            "name": "Wireless Mouse",
            "category": "Accessories",
            "quantity": 2,
            "price": 25.0,
            "reorder_level": 6,
        },
        104: {
            "name": "Office Headset",
            "category": "Audio",
            "quantity": 10,
            "price": 45.0,
            "reorder_level": 4,
        },
        105: {
            "name": "Laser Printer",
            "category": "Devices",
            "quantity": 3,
            "price": 240.0,
            "reorder_level": 3,
        },
    }


def build_inventory_dataframe(inventory_dict: dict) -> pd.DataFrame:
    """Convert inventory dictionary into a clean DataFrame."""
    rows = []
    for item_id, details in inventory_dict.items():
        qty = details["quantity"]
        price = details["price"]
        reorder = details["reorder_level"]
        total_value = qty * price
        status = "Low Stock" if qty <= reorder else "In Stock"

        rows.append({
            "ID": item_id,
            "Item Name": details["name"],
            "Category": details.get("category", "General"),
            "Quantity": qty,
            "Reorder Level": reorder,
            "Unit Price": round(price, 2),
            "Total Value": round(total_value, 2),
            "Status": status,
        })

    columns = [
        "ID",
        "Item Name",
        "Category",
        "Quantity",
        "Reorder Level",
        "Unit Price",
        "Total Value",
        "Status",
    ]
    return pd.DataFrame(rows, columns=columns) if rows else pd.DataFrame(columns=columns)


def calculate_total_inventory_value(inventory_dict: dict) -> float:
    """Calculate total monetary value of all items in inventory."""
    return sum(item["quantity"] * item["price"] for item in inventory_dict.values())


def get_low_stock_items(inventory_dict: dict) -> list:
    """Identify items at or below reorder level with suggested restock amount."""
    alerts = []
    for item_id, item in inventory_dict.items():
        if item["quantity"] <= item["reorder_level"]:
            suggested_order = max((item["reorder_level"] * 2) - item["quantity"], 1)
            alerts.append({
                "ID": item_id,
                "Item Name": item["name"],
                "Current Quantity": item["quantity"],
                "Reorder Level": item["reorder_level"],
                "Suggested Restock": suggested_order,
            })
    return alerts


df = build_inventory_dataframe(st.session_state.inventory)
total_value = calculate_total_inventory_value(st.session_state.inventory)
low_stock = get_low_stock_items(st.session_state.inventory)
total_units = int(df["Quantity"].sum()) if not df.empty else 0

st.divider()

# Summary metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Items", len(st.session_state.inventory))
col2.metric("Total Units", total_units)
col3.metric("Inventory Value", f"${total_value:,.2f}")
col4.metric("Low Stock Items", len(low_stock))

st.divider()

# Low stock alerts
if low_stock:
    st.warning(f"{len(low_stock)} item(s) need restocking:")
    st.dataframe(pd.DataFrame(low_stock), use_container_width=True, hide_index=True)
else:
    st.success("All items are above their reorder level.")

st.divider()

# Tabs for operations and analytics
tab1, tab2, tab3, tab4 = st.tabs([
    "Inventory Table",
    "Add Item",
    "Update / Delete",
    "Charts",
])

with tab1:
    st.subheader("Inventory Overview")
    search_col, filter_col = st.columns([2, 1])

    with search_col:
        search_query = st.text_input("Search by ID, Item Name, or Category").strip().lower()
    with filter_col:
        status_filter = st.selectbox("Status Filter", ["All", "In Stock", "Low Stock"])

    filtered_df = df.copy()
    if search_query and not filtered_df.empty:
        mask = (
            filtered_df["Item Name"].str.lower().str.contains(search_query, na=False)
            | filtered_df["Category"].str.lower().str.contains(search_query, na=False)
            | filtered_df["ID"].astype(str).str.contains(search_query, na=False)
        )
        filtered_df = filtered_df[mask]

    if status_filter != "All" and not filtered_df.empty:
        filtered_df = filtered_df[filtered_df["Status"] == status_filter]

    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    if not filtered_df.empty:
        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download CSV Report",
            data=csv_bytes,
            file_name="inventory_report.csv",
            mime="text/csv",
        )

with tab2:
    st.subheader("Add New Item")
    with st.form("add_item_form", clear_on_submit=True):
        left_col, right_col = st.columns(2)

        with left_col:
            new_id = st.number_input("Item ID", min_value=1, step=1)
            new_name = st.text_input("Item Name").strip()
            new_category = st.selectbox(
                "Category",
                ["Devices", "Monitors", "Accessories", "Audio", "Other"],
            )

        with right_col:
            new_quantity = st.number_input("Quantity", min_value=0, step=1, value=5)
            new_price = st.number_input("Unit Price ($)", min_value=0.0, step=1.0, value=25.0)
            new_reorder = st.number_input("Reorder Level", min_value=0, step=1, value=4)

        submitted = st.form_submit_button("Add Item")
        if submitted:
            if not new_name:
                st.error("Please enter an item name.")
            elif int(new_id) in st.session_state.inventory:
                st.error("Item ID already exists. Please enter a unique ID.")
            else:
                st.session_state.inventory[int(new_id)] = {
                    "name": new_name,
                    "category": new_category,
                    "quantity": int(new_quantity),
                    "price": float(new_price),
                    "reorder_level": int(new_reorder),
                }
                st.success(f"Added '{new_name}' successfully.")
                st.rerun()

with tab3:
    st.subheader("Update or Delete Existing Item")
    if not st.session_state.inventory:
        st.info("No items available in inventory.")
    else:
        item_options = {
            f"{item_id} - {details['name']}": item_id
            for item_id, details in st.session_state.inventory.items()
        }
        selected_label = st.selectbox("Select Item", list(item_options.keys()))
        selected_id = item_options[selected_label]
        current_item = st.session_state.inventory[selected_id]

        with st.form("update_item_form"):
            u1, u2, u3 = st.columns(3)
            with u1:
                updated_qty = st.number_input(
                    "Quantity", min_value=0, step=1, value=int(current_item["quantity"])
                )
            with u2:
                updated_price = st.number_input(
                    "Unit Price ($)", min_value=0.0, step=1.0, value=float(current_item["price"])
                )
            with u3:
                updated_reorder = st.number_input(
                    "Reorder Level",
                    min_value=0,
                    step=1,
                    value=int(current_item["reorder_level"]),
                )

            if st.form_submit_button("Update Item"):
                st.session_state.inventory[selected_id]["quantity"] = int(updated_qty)
                st.session_state.inventory[selected_id]["price"] = float(updated_price)
                st.session_state.inventory[selected_id]["reorder_level"] = int(updated_reorder)
                st.success(f"Updated '{current_item['name']}' successfully.")
                st.rerun()

        if st.button("Delete Item"):
            removed_name = st.session_state.inventory.pop(selected_id)["name"]
            st.warning(f"Deleted '{removed_name}' from inventory.")
            st.rerun()

with tab4:
    st.subheader("Visual Analytics")
    if df.empty:
        st.info("Add items to view charts.")
    else:
        chart_left, chart_right = st.columns(2)
        with chart_left:
            st.write("**Quantity vs. Reorder Level**")
            st.bar_chart(df.set_index("Item Name")[["Quantity", "Reorder Level"]])
        with chart_right:
            st.write("**Total Value by Category ($)**")
            st.bar_chart(df.groupby("Category")["Total Value"].sum())
