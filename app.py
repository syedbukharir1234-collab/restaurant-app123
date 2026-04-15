import streamlit as st
import pandas as pd
from datetime import datetime
import uuid
import os

# -------------------------------
# LOAD MENU FROM FILE
# -------------------------------
def load_menu():
    if os.path.exists("menu.csv"):
        return pd.read_csv("menu.csv")
    else:
        df = pd.DataFrame({
            "Item": ["Burger", "Pizza", "Fries", "Biryani", "Drink"],
            "Price": [500, 1200, 300, 250, 150]
        })
        df.to_csv("menu.csv", index=False)
        return df

menu_df = load_menu()

# convert to dict
menu = dict(zip(menu_df["Item"], menu_df["Price"]))

# -------------------------------
# TITLE
# -------------------------------
st.title("🍽️ Smart Restaurant POS System")

# -------------------------------
# OWNER MENU MANAGEMENT
# -------------------------------
st.header("⚙️ Owner Menu Management")

with st.expander("➕ Add New Menu Item"):
    new_item = st.text_input("Item Name")
    new_price = st.number_input("Price", min_value=0)

    if st.button("Add Item"):
        if new_item:
            menu_df.loc[len(menu_df)] = [new_item, new_price]
            menu_df.to_csv("menu.csv", index=False)
            st.success("Item Added! Refresh page")

with st.expander("❌ Delete Menu Item"):
    delete_item = st.selectbox("Select Item to Delete", menu_df["Item"])

    if st.button("Delete Item"):
        menu_df = menu_df[menu_df["Item"] != delete_item]
        menu_df.to_csv("menu.csv", index=False)
        st.success("Item Deleted! Refresh page")

# refresh menu
menu = dict(zip(menu_df["Item"], menu_df["Price"]))

# -------------------------------
# CUSTOMER INFO
# -------------------------------
st.header("👤 Customer Details")

customer_name = st.text_input("Customer Name")
table_no = st.text_input("Table Number")

# -------------------------------
# ORDER SECTION
# -------------------------------
st.header("🛒 Place Order")

selected_items = {}
total_bill = 0

for item, price in menu.items():
    col1, col2 = st.columns([2,1])

    with col1:
        selected = st.checkbox(f"{item} - Rs {price}", key=f"check_{item}")

    with col2:
        qty = st.number_input("Qty", min_value=0, step=1, key=f"qty_{item}")

    if selected and qty > 0:
        selected_items[item] = qty
        total_bill += price * qty

if selected_items:
    st.write(f"### 💰 Total Bill: Rs {total_bill}")

# -------------------------------
# PLACE ORDER
# -------------------------------
if st.button("✅ Place Order"):

    if not selected_items or not customer_name or not table_no:
        st.warning("⚠️ Fill all details + select items")
    else:
        order_id = str(uuid.uuid4())[:8]

        order_list = []
        for item, qty in selected_items.items():
            order_list.append({
                "Order_ID": order_id,
                "Customer": customer_name,
                "Table": table_no,
                "Item": item,
                "Quantity": qty,
                "Price": menu[item] * qty,
                "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Status": "Pending"
            })

        order_df = pd.DataFrame(order_list)

        try:
            old_data = pd.read_csv("orders.csv")
            final_df = pd.concat([old_data, order_df], ignore_index=True)
        except:
            final_df = order_df

        final_df.to_csv("orders.csv", index=False)

        st.success(f"✅ Order Placed! ID: {order_id}")

# -------------------------------
# DASHBOARD
# -------------------------------
st.header("📊 Owner Dashboard")

try:
    data = pd.read_csv("orders.csv")

    st.subheader("🟡 Pending Orders")
    pending = data[data["Status"] == "Pending"]

    if not pending.empty:
        st.dataframe(pending)

        order_to_update = st.selectbox("Select Order ID", pending["Order_ID"].unique())

        if st.button("🚚 Mark Delivered"):
            data.loc[data["Order_ID"] == order_to_update, "Status"] = "Delivered"
            data.to_csv("orders.csv", index=False)
            st.success("Order Delivered!")

    st.subheader("🟢 Delivered Orders")
    delivered = data[data["Status"] == "Delivered"]

    st.dataframe(delivered)

    st.subheader("📈 Analytics")
    st.write("### 💰 Total Sales")
    st.success(f"Rs {data['Price'].sum()}")

    st.write("### 🔥 Most Sold Item")
    st.write(data["Item"].value_counts())

except:
    st.warning("No orders yet")

