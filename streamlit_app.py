import streamlit as st
import pandas as pd
from datetime import datetime
# PAGE SETTINGS
st.set_page_config(
    page_title="Suneetha Enterprises",
    page_icon="💊",
    layout="wide"
)

st.markdown("""
<style>

div.stButton > button:first-child {
    width: 100%;
    height: 80px;
    font-size: 18px;
    font-weight: bold;
    border-radius: 12px;
    border: none;
}

</style>
""", unsafe_allow_html=True)

# READ EXCEL DATA
uploaded_file = st.file_uploader(
    "Upload Current Stock File",
    type=["xlsx"]
)

master_products = pd.read_excel(
    "data/images/InventoryData.xlsx",
    sheet_name="Products"
)

if uploaded_file is not None:

    st.toast(
    f"✅ {uploaded_file.name} uploaded successfully!"
)

    st.info(
        f"📅 Inventory processed on: {datetime.now().strftime('%d-%m-%Y %H:%M')}"
    )

    uploaded_products = pd.read_excel(uploaded_file)

    products = pd.merge(
        uploaded_products,
        master_products[
            [
                "Product Name",
                "Supplier Name",
                "Minimum Stock"
            ]
        ],
        on="Product Name",
        how="left"
    )

else:

    st.markdown(
        """
        <h2 style='text-align:center; color:#008000;'>
        Welcome to Smart Medical Inventory Reorder System
        </h2>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style='text-align:center; font-size:20px;'>

        Automatically identify low-stock medicines,
        generate reorder recommendations,
        and manage supplier communication.

        <br><br>

        📤 Please upload the latest inventory file to continue.

        </div>
        """,
        unsafe_allow_html=True
    )

    st.stop()

suppliers = pd.read_excel(
    "data/images/InventoryData.xlsx",
    sheet_name="Suppliers"
)

sales = pd.read_excel(
    "data/images/InventoryData.xlsx",
    sheet_name="Sales Data"
)

products = products.loc[
    :, ~products.columns.str.contains("^Unnamed")
]

low_stock = products[
    products["Current Stock"]
    < products["Minimum Stock"]
]
suppliers_to_contact = low_stock["Supplier Name"].unique()
recommendations = pd.DataFrame({
    "Product Name": low_stock["Product Name"],
    "Current Stock": low_stock["Current Stock"],
    "Minimum Stock": low_stock["Minimum Stock"]
})

recommendations["Suggested Order Qty"] = (
    recommendations["Minimum Stock"] * 3
    - recommendations["Current Stock"]
)

recommendations["Suggested Order Qty"] = (
    recommendations["Suggested Order Qty"]
).clip(lower=0)


if len(low_stock) > 0:
    st.warning(
        f"⚠️ {len(low_stock)} products require reordering."
    )
else:
    st.success(
        "✅ All products are sufficiently stocked."
    )

#LOGO
col1, col2, col3 = st.columns([1,1,1])

with col2:
    st.image(
        "data/images/logo.JPG",
        width=300
    )

# COMPANY NAME

st.markdown(
    """
    <h1 style='text-align:center; color:#00A8E8;'>
    SUNEETHA ENTERPRISES
    </h1>
    """,
    unsafe_allow_html=True
)
# SUBTITLE
st.markdown(
    """
    <h3 style='text-align:center; color:#FFD700;'>
    Medical Inventory Reorder Management System
    </h3>
    """,
    unsafe_allow_html=True
)

# WELCOME TEXT

st.markdown(
    """
    <h2 style='text-align:center; color:#008000;'>
    Welcome to the Medical Inventory Reorder Dashboard
    </h2>
    """,
    unsafe_allow_html=True
)

st.divider()

# DASHBOARD
st.markdown("## Dashboard")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.markdown(
    """
    <style>
    div[data-testid="column"]:nth-of-type(1) button {
        background-color: #FFB74D;
        color: black;
    }
    </style>
    """,
    unsafe_allow_html=True
)

    if st.button(f"📦 Low Stock Items ({len(low_stock)})"):
        st.session_state.show_low_stock = True

    if st.session_state.get("show_low_stock", False):
        st.subheader("📦 Low Stock Products")

        for product in low_stock["Product Name"]:
            st.write(product)

with col2:

    if st.button(
        f"🚚 Suppliers to Contact ({len(suppliers_to_contact)})"
    ):
        st.session_state.show_suppliers = True

    if st.session_state.get("show_suppliers", False):
        st.subheader("🚚 Suppliers")

        for supplier in suppliers_to_contact:
            st.write(supplier)

with col3:

    if st.button("📋 Reorder Recommendations"):
        st.session_state.show_recommendations = True

    if st.session_state.get(
        "show_recommendations",
        False
    ):

        st.subheader(
            "📋 Reorder Recommendations"
        )

        st.dataframe(
            recommendations[
                [
                    "Product Name",
                    "Current Stock",
                    "Suggested Order Qty"
                ]
            ]
        )
with col4:

    if st.button("📧 Generate Emails"):
        st.session_state.show_emails = True

    if st.session_state.get("show_emails", False):

        st.subheader("📧 Supplier Emails")

        for supplier in suppliers_to_contact:

            supplier_products = low_stock[
                low_stock["Supplier Name"] == supplier
            ]

            email_row = suppliers[
                suppliers["Supplier Name"] == supplier
            ]

            if not email_row.empty:
                supplier_email = email_row.iloc[0]["Email"]
            else:
                supplier_email = "Email Not Found"

            st.markdown(f"### {supplier}")
            st.write(f"📩 {supplier_email}")

            email_text = f"""
Subject: Reorder Request

Respected {supplier},

The following products require replenishment:

"""

            for _, row in supplier_products.iterrows():

                qty = (
                    row["Minimum Stock"] * 3
                    - row["Current Stock"]
                )

                email_text += (
                    f"- {row['Product Name']} "
                    f"({int(qty)} units)\n"
                )

            email_text += """

Kindly confirm availability and delivery timelines.

Regards,
Satyanath Koppana
Suneetha Enterprises
"""

            st.text_area(
                f"Email for {supplier}",
                email_text,
                height=250
            )

#downloading the reorder recommendation list
csv = recommendations.to_csv(index=False)

st.download_button(
    label="📥 Download Reorder Report",
    data=csv,
    file_name="reorder_report.csv",
    mime="text/csv"
)

