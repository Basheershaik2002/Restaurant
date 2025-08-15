# app.py
import streamlit as st
import sqlite3
from datetime import datetime

# -----------------------
# Database functions
# -----------------------
def get_menu():
    conn = sqlite3.connect("restaurant.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, item_name, price FROM menu")
    items = cursor.fetchall()
    conn.close()
    return items

def save_order(customer_name, items, subtotal, gst, total):
    conn = sqlite3.connect("restaurant.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO orders (customer_name, order_date, items, subtotal, gst, total)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        customer_name,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        items,
        subtotal,
        gst,
        total
    ))
    conn.commit()
    conn.close()

# -----------------------
# Streamlit UI
# -----------------------
st.title("🍽 Restaurant Billing System")

customer_name = st.text_input("Customer Name")

menu_items = get_menu()
if not menu_items:
    st.warning("⚠ Menu is empty! Please add items to the menu table.")
else:
    # Convert to dictionary for price lookup
    menu_dict = {item[1]: item[2] for item in menu_items}
    menu_names = [item[1] for item in menu_items]

    selected_items = []
    subtotal = 0

    st.subheader("Select Items")
    for name in menu_names:
        qty = st.number_input(f"{name} (₹{menu_dict[name]})", min_value=0, step=1)
        if qty > 0:
            selected_items.append((name, qty))
            subtotal += menu_dict[name] * qty

    gst = subtotal * 0.05  # 5% GST
    total = subtotal + gst

    if selected_items:
        st.subheader("🧾 Bill Summary")
        st.write(f"**Subtotal:** ₹{subtotal:.2f}")
        st.write(f"**GST (5%):** ₹{gst:.2f}")
        st.write(f"**Total:** ₹{total:.2f}")

        if st.button("💾 Save Order"):
            items_str = ", ".join([f"{name} x{qty}" for name, qty in selected_items])
            save_order(customer_name, items_str, subtotal, gst, total)
            st.success("✅ Order saved successfully!")
    else:
        st.info("Please select at least one item to place an order.")
