import streamlit as st
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
import io

st.set_page_config(page_title="KINGDC Platform", layout="wide")

# --- NAVIGATION ---
page = st.sidebar.radio("Navigation", ["🧾 Receipt System", "📊 Dashboard"])

# --- SESSION STATE ---
if "cart" not in st.session_state:
    st.session_state["cart"] = []

if "sales" not in st.session_state:
    st.session_state["sales"] = []

# ========================= RECEIPT SYSTEM =========================
if page == "🧾 Receipt System":

    st.title("🧾 KINGDC RECEIPT SYSTEM")

    store_name = st.text_input("Store Name", "Kingdc Store")
    customer = st.text_input("Customer Name")
    tax_rate = st.slider("Tax (%)", 0, 20, 5)

    # --- LOGO UPLOAD ---
    logo = st.file_uploader("Upload Store Logo (optional)", type=["png", "jpg"])

    # --- ADD ITEM ---
    st.subheader("Add Item")
    col1, col2 = st.columns(2)

    item_name = col1.text_input("Item Name")
    item_price = col2.number_input("Price", min_value=0.0, step=1.0)

    if st.button("Add Item"):
        if item_name:
            st.session_state["cart"].append((item_name, item_price))
            st.success(f"{item_name} added")
        else:
            st.warning("Enter item name")

    # --- DISPLAY ITEMS ---
    subtotal = 0

    for i, (name, price) in enumerate(st.session_state["cart"]):
        col_item, col_p, col_rm = st.columns([3, 1, 1])
        col_item.write(name)
        col_p.write(f"${price}")

        if col_rm.button("❌", key=f"remove_{i}"):
            st.session_state["cart"].pop(i)
            st.rerun()

        subtotal += price

    tax = subtotal * (tax_rate / 100)
    total = subtotal + tax

    st.markdown("---")
    st.write(f"Subtotal: ${subtotal}")
    st.write(f"Tax: ${round(tax, 2)}")
    st.subheader(f"Total: ${round(total, 2)}")

    # --- PDF FUNCTION ---
    def create_pdf():
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer)
        styles = getSampleStyleSheet()

        elements = []

        # LOGO - Handle in-memory without creating a temp file
        if logo:
            logo_img = Image(io.BytesIO(logo.getvalue()), width=100, height=50)
            elements.append(logo_img)

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        elements.append(Paragraph(f"<b>{store_name}</b>", styles["Title"]))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph(f"Customer: {customer}", styles["Normal"]))
        elements.append(Paragraph(f"Date: {now}", styles["Normal"]))
        elements.append(Spacer(1, 10))

        elements.append(Paragraph("<b>Items</b>", styles["Heading2"]))

        for name, price in st.session_state["cart"]:
            elements.append(Paragraph(f"{name} - ${price}", styles["Normal"]))

        elements.append(Spacer(1, 10))
        elements.append(Paragraph(f"Subtotal: ${subtotal}", styles["Normal"]))
        elements.append(Paragraph(f"Tax: ${round(tax, 2)}", styles["Normal"]))
        elements.append(Paragraph(f"<b>Total: ${round(total, 2)}</b>", styles["Heading2"]))

        elements.append(Spacer(1, 20))
        elements.append(Paragraph("Thank you for your purchase!", styles["Normal"]))

        doc.build(elements)
        buffer.seek(0)
        return buffer

    # --- GENERATE RECEIPT ---
    if st.button("Generate PDF Receipt"):
        if not st.session_state["cart"]:
            st.error("Cart is empty!")
        else:
            pdf = create_pdf()

            # SAVE SALE FOR DASHBOARD
            st.session_state["sales"].append({
                "date": datetime.now(),
                "total": total
            })

            st.download_button(
                label="Download Receipt PDF",
                data=pdf,
                file_name=f"receipt_{datetime.now().strftime('%H%M%S')}.pdf",
                mime="application/pdf"
            )

# ========================= DASHBOARD =========================
elif page == "📊 Dashboard":

    st.title("📊 BUSINESS DASHBOARD")

    sales = st.session_state["sales"]

    if not sales:
        st.info("No sales yet. Go to the Receipt System to make a sale.")
    else:
        total_sales = sum(s["total"] for s in sales)
        total_orders = len(sales)

        # Use columns for a cleaner layout
        m1, m2 = st.columns(2)
        m1.metric("Total Revenue", f"${round(total_sales, 2)}")
        m2.metric("Total Orders", total_orders)

        st.subheader("Recent Sales")
        for s in sales[::-1]:
            st.write(f"{s['date'].strftime('%Y-%m-%d %H:%M')} → **${round(s['total'], 2)}**")
        
        st.divider()
        st.info("Tip: Sales data is currently stored in session state and will reset if the app is refreshed.")