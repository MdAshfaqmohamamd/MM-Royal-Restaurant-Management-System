# app.py
import streamlit as st
import requests
from datetime import datetime, timedelta

st.set_page_config(page_title="MM Royal POS System", layout="wide", page_icon="🍔")

# Constants
BACKEND_URL = "https://mm-royal-restaurant-management-system.onrender.com"  # Update to matching cloud domain on production deploy
GOOGLE_FORM_URL = "https://forms.gle/YOUR_GOOGLE_FORM_MOCK_LINK" # Replace with your direct Google Form URL

MENU = {
    "Pulaos (Unlimited)": {
        "Chicken Fry Piece Pulao": {"price": 159, "img": "🍗"},
        "Chicken 65 Pulao": {"price": 199, "img": "🌶️"},
        "Spl Combo Pulao": {"price": 249, "img": "🍱"},
        "Pulao Rice": {"price": 100, "img": "🍚"},
        "Nizamabad Nawabi Pulao": {"price": 249, "img": "👑"}
    },
    "Biryanis (Unlimited)": {
        "Chicken Dum Biryani": {"price": 139, "img": "🥘"},
        "Chicken Fry Biryani": {"price": 159, "img": "🍗"},
        "Chicken 65 Biryani": {"price": 179, "img": "🌶️"},
        "Chicken Dum Roast Biryani": {"price": 179, "img": "🔥"},
        "Egg Biryani": {"price": 99, "img": "🥚"},
        "Spl Combo Biryani": {"price": 199, "img": "🍛"},
        "Nizamabad Nawabi Biryani": {"price": 249, "img": "👑"},
        "Biryani Rice": {"price": 99, "img": "🌾"}
    },
    "Bagara's (Unlimited)": {
        "Bagara Rice with Chicken Curry": {"price": 129, "img": "🍛"}
    },
    "Family Packs": {
        "Chicken Dum Biryani (Family)": {"price": 500, "img": "👨‍👩‍👧‍👦"},
        "Chicken Fry Piece Biryani (Family)": {"price": 600, "img": "🍗"},
        "Chicken 65 Biryani (Family)": {"price": 700, "img": "🌶️"},
        "Chicken Dum Roast Biryani (Family)": {"price": 750, "img": "🔥"}
    },
    "Starters": {
        "Chicken 65": {"price": 120, "img": "🍗"},
        "Chicken Fry": {"price": 100, "img": "🍳"},
        "Chicken Pakoda": {"price": 90, "img": "🍿"},
        "Chicken Lollipop": {"price": 100, "img": "🍭"},
        "Leg Piece": {"price": 120, "img": "🍗"},
        "Pepper Chicken": {"price": 150, "img": "🧂"},
        "Andhra Chicken Fry": {"price": 100, "img": "🔥"},
        "Spicy Chicken Fry": {"price": 100, "img": "🌶️"}
    },
    "Fast Food": {
        "Chicken Fried Rice": {"price": 80, "img": "🍚"},
        "Egg Fried Rice": {"price": 70, "img": "🥚"},
        "Schezwan Chicken Fried Rice": {"price": 90, "img": "🔥"},
        "Schezwan Egg Fried Rice": {"price": 80, "img": "🌶️"},
        "Double Egg Chicken Fried Rice": {"price": 90, "img": "🍳"},
        "Chicken Manchurian": {"price": 120, "img": "🧆"},
        "Veg Manchurian": {"price": 70, "img": "🥦"}
    },
    "Noodles": {
        "Chicken Noodles": {"price": 80, "img": "🍜"},
        "Egg Noodles": {"price": 70, "img": "🥚"},
        "Schezwan Chicken Noodles": {"price": 90, "img": "🌶️"},
        "Schezwan Egg Noodles": {"price": 80, "img": "🔥"}
    },
    "Veg Rice & Noodles": {
        "Veg Fried Rice": {"price": 80, "img": "🥦"},
        "Zeera Rice": {"price": 70, "img": "🌾"},
        "Veg Manchurian Rice": {"price": 90, "img": "🥗"},
        "Veg Noodles": {"price": 60, "img": "🍜"},
        "Schezwan Veg Noodles": {"price": 60, "img": "🌶️"},
        "Veg Manchurian Noodles": {"price": 70, "img": "🧆"}
    },
    "Cool Drinks": {
        "Soft Drinks": {"price": 40, "img": "🥤"},
        "Lassi": {"price": 60, "img": "🥛"},
        "Butter Milk": {"price": 30, "img": "🥛"}
    }
}

# Session State Initializations
if "cart" not in st.session_state:
    st.session_state.cart = {}

st.title("👑 MM Royal Restaurant Management System")
st.markdown(f"[📋 Submit Feedback via Google Form]({GOOGLE_FORM_URL})")

tabs = st.tabs(["🛒 Order Front-Desk / POS", "📊 Admin Management Panel"])

with tabs[0]:
    col_menu, col_cart = st.columns([2, 1])
    
    with col_menu:
        st.subheader("Menu List")
        for category, items in MENU.items():
            with st.expander(category, expanded=True):
                for item_name, details in items.items():
                    c1, c2, c3, c4 = st.columns([1, 3, 2, 2])
                    c1.markdown(f"### {details['img']}")
                    c2.markdown(f"**{item_name}**\n\n₹{details['price']}")
                    
                    # Custom Increment/Decrement Blocks using session state memory
                    current_qty = st.session_state.cart.get(item_name, 0)
                    
                    with c3:
                        sub_col1, sub_col2, sub_col3 = st.columns([1,1,1])
                        if sub_col1.button("➖", key=f"dec_{item_name}"):
                            if current_qty > 0:
                                st.session_state.cart[item_name] = current_qty - 1
                                st.rerun()
                        sub_col2.markdown(f"### {current_qty}")
                        if sub_col3.button("➕", key=f"inc_{item_name}"):
                            st.session_state.cart[item_name] = current_qty + 1
                            st.rerun()

    with col_cart:
        st.subheader("Current Bill Basket")
        bill_items = []
        grand_total = 0.0
        
        for category, items in MENU.items():
            for item_name, details in items.items():
                qty = st.session_state.cart.get(item_name, 0)
                if qty > 0:
                    item_total = qty * details['price']
                    grand_total += item_total
                    bill_items.append({
                        "item_name": item_name,
                        "quantity": qty,
                        "amount": item_total
                    })
                    st.write(f"**{item_name}** x {qty} = ₹{item_total}")
        
        st.write("---")
        st.write(f"### Total Bill Amount: ₹{grand_total}")
        
        if bill_items:
            payment_mode = st.radio("Payment Method", ["Cash", "Online"], horizontal=True)
            order_type = st.radio("Service Type", ["Dining", "Parcel"], horizontal=True)
            
            if st.button("Confirm Order & Print Receipt", type="primary"):
                payload = {
                    "items": bill_items,
                    "payment_mode": payment_mode,
                    "order_type": order_type
                }
                try:
                    response = requests.post(f"{BACKEND_URL}/api/orders", json=payload)
                    if response.status_code == 200:
                        st.success("Receipt printed! Transaction compiled successfully.")
                        st.session_state.cart = {}
                        st.rerun()
                    else:
                        st.error("Engine mismatch encountered running backend parameters.")
                except Exception:
                    st.error("Could not sync with the core transaction server.")

with tabs[1]:
    st.subheader("🕵️ Admin Operations & Historical Analytics Ledger")
    
    filter_mode = st.radio(
        "Select Report Range Focus:", 
        ["Today", "Yesterday", "Day Before Yesterday", "Specific Calendar Date"], 
        horizontal=True
    )
    
    target_query_date = datetime.now()
    if filter_mode == "Yesterday":
        target_query_date = datetime.now() - timedelta(days=1)
    elif filter_mode == "Day Before Yesterday":
        target_query_date = datetime.now() - timedelta(days=2)
    elif filter_mode == "Specific Calendar Date":
        target_query_date = st.date_input("Pick Historical Target Date", value=datetime.now())
        
    formatted_date_string = target_query_date.strftime("%Y-%m-%d")
    
    st.info(f"Displaying ledger records tracking: **{formatted_date_string}**")
    
    try:
        response = requests.get(f"{BACKEND_URL}/api/analytics", params={"target_date": formatted_date_string})
        if response.status_code == 200:
            data = response.json()
            st.metric(label="End-Of-Day (EOD) Net Amount Collected", value=f"₹ {data['total_collected']:.2f}")
            
            if data["orders"]:
                st.dataframe(data["orders"], use_container_width=True)
            else:
                st.warning("No sales transactions logged across database rows for this timeframe.")
        else:
            st.error("Failed to parse remote records safely.")
    except Exception:
        st.error("System structural error: Execute 'uvicorn main:app --reload' concurrently.")
