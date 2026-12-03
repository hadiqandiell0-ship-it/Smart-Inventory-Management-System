import streamlit as st
import pandas as pd

# Lab 2 & Lab 3: Variables, data types (str, int, float), and f-strings

# Item 1: iPhone 18 Pro Max (Burgundy)
item1_id = 101
item1_model = "iPhone 18 Pro Max"
item1_color = "Burgundy"
item1_qty = 9
item1_price = 1299.0
item1_reorder = 5

# Item 2: iPhone 18 Pro Max (Black)
item2_id = 102
item2_model = "iPhone 18 Pro Max"
item2_color = "Black"
item2_qty = 3
item2_price = 1299.0
item2_reorder = 5

# Item 3: iPhone 18 Pro (Burgundy)
item3_id = 103
item3_model = "iPhone 18 Pro"
item3_color = "Burgundy"
item3_qty = 11
item3_price = 1149.0
item3_reorder = 5

# Item 4: iPhone 18 Pro (Black)
item4_id = 104
item4_model = "iPhone 18 Pro"
item4_color = "Black"
item4_qty = 4
item4_price = 1149.0
item4_reorder = 5

# Item 5: MacBook Pro 16" (M5 Max)
item5_id = 105
item5_model = 'MacBook Pro 16" (M5 Max)'
item5_color = "Space Black"
item5_qty = 6
item5_price = 2499.0
item5_reorder = 3

# Item 6: Apple Watch Series 12
item6_id = 106
item6_model = "Apple Watch Series 12"
item6_color = "Black"
item6_qty = 2
item6_price = 429.0
item6_reorder = 4

# Lab 4: Arithmetic operations for total value per item and overall inventory
val1 = item1_qty * item1_price
val2 = item2_qty * item2_price
val3 = item3_qty * item3_price
val4 = item4_qty * item4_price
val5 = item5_qty * item5_price
val6 = item6_qty * item6_price

total_inventory_value = val1 + val2 + val3 + val4 + val5 + val6
total_units = item1_qty + item2_qty + item3_qty + item4_qty + item5_qty + item6_qty

# Lab 6: While loop for interactive menu
choice = ""
while choice != "4":
    print("\n=== Smart Inventory System (iSystem) ===")
    print("1. Show All Items & Stock Status")
    print("2. Show Low Stock Alerts")
    print("3. Search Item by Model or Color")
    print("4. Exit")

    # Lab 2 & Lab 7: String input with .strip()
    choice = input("Choose an option (1-4): ").strip()

    # Lab 5: Conditional statements (if / elif / else)
    if choice == "1":
        print(f"\n[{item1_id}] {item1_model} | {item1_color} | Qty: {item1_qty} | Price: ${item1_price} | Total: ${val1}")
        if item1_qty <= item1_reorder:
            print("   Status: Low Stock")
        else:
            print("   Status: In Stock")

        print(f"[{item2_id}] {item2_model} | {item2_color} | Qty: {item2_qty} | Price: ${item2_price} | Total: ${val2}")
        if item2_qty <= item2_reorder:
            print("   Status: Low Stock")
        else:
            print("   Status: In Stock")

        print(f"[{item3_id}] {item3_model} | {item3_color} | Qty: {item3_qty} | Price: ${item3_price} | Total: ${val3}")
        if item3_qty <= item3_reorder:
            print("   Status: Low Stock")
        else:
            print("   Status: In Stock")

        print(f"[{item4_id}] {item4_model} | {item4_color} | Qty: {item4_qty} | Price: ${item4_price} | Total: ${val4}")
        if item4_qty <= item4_reorder:
            print("   Status: Low Stock")
        else:
            print("   Status: In Stock")

        print(f"[{item5_id}] {item5_model} | {item5_color} | Qty: {item5_qty} | Price: ${item5_price} | Total: ${val5}")
        if item5_qty <= item5_reorder:
            print("   Status: Low Stock")
        else:
            print("   Status: In Stock")

        print(f"[{item6_id}] {item6_model} | {item6_color} | Qty: {item6_qty} | Price: ${item6_price} | Total: ${val6}")
        if item6_qty <= item6_reorder:
            print("   Status: Low Stock")
        else:
            print("   Status: In Stock")

        print(f"\nTotal Units: {total_units}")
        print(f"Total Inventory Value: ${total_inventory_value:,.2f}")

    elif choice == "2":
        print("\n--- Low Stock Alerts ---")
        if item1_qty <= item1_reorder:
            print(f"Alert: {item1_model} ({item1_color}) -> Qty: {item1_qty}, Reorder Level: {item1_reorder}")
        if item2_qty <= item2_reorder:
            print(f"Alert: {item2_model} ({item2_color}) -> Qty: {item2_qty}, Reorder Level: {item2_reorder}")
        if item3_qty <= item3_reorder:
            print(f"Alert: {item3_model} ({item3_color}) -> Qty: {item3_qty}, Reorder Level: {item3_reorder}")
        if item4_qty <= item4_reorder:
            print(f"Alert: {item4_model} ({item4_color}) -> Qty: {item4_qty}, Reorder Level: {item4_reorder}")
        if item5_qty <= item5_reorder:
            print(f"Alert: {item5_model} ({item5_color}) -> Qty: {item5_qty}, Reorder Level: {item5_reorder}")
        if item6_qty <= item6_reorder:
            print(f"Alert: {item6_model} ({item6_color}) -> Qty: {item6_qty}, Reorder Level: {item6_reorder}")

    elif choice == "3":
        # Lab 7: String methods .strip(), .lower(), and membership operator 'in'
        search_word = input("Enter model or color to search: ").strip().lower()
        found = False

        if search_word in item1_model.lower() or search_word in item1_color.lower():
            print(f"Found: [{item1_id}] {item1_model} ({item1_color}) - Qty: {item1_qty}")
            found = True
        if search_word in item2_model.lower() or search_word in item2_color.lower():
            print(f"Found: [{item2_id}] {item2_model} ({item2_color}) - Qty: {item2_qty}")
            found = True
        if search_word in item3_model.lower() or search_word in item3_color.lower():
            print(f"Found: [{item3_id}] {item3_model} ({item3_color}) - Qty: {item3_qty}")
            found = True
        if search_word in item4_model.lower() or search_word in item4_color.lower():
            print(f"Found: [{item4_id}] {item4_model} ({item4_color}) - Qty: {item4_qty}")
            found = True
        if search_word in item5_model.lower() or search_word in item5_color.lower():
            print(f"Found: [{item5_id}] {item5_model} ({item5_color}) - Qty: {item5_qty}")
            found = True
        if search_word in item6_model.lower() or search_word in item6_color.lower():
            print(f"Found: [{item6_id}] {item6_model} ({item6_color}) - Qty: {item6_qty}")
            found = True

        if not found:
            print("No matching item found.")

    elif choice == "4":
        print("Exiting program. Goodbye!")

    else:
        print("Invalid choice. Please enter 1, 2, 3, or 4.")
