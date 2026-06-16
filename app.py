#read the iventory data
import pandas as pd
#read the products sheet
products = pd.read_excel(
    "data/InventoryData.xlsx",
    sheet_name="Products"
)
# Remove empty columns
products = products.loc[:, ~products.columns.str.contains('^Unnamed')]
print("Products Sheet:")
print(products.head())
print("\nProducts needing reorder:")
#identifying the low stock products
low_stock = products[
    products["Current Stock"] < products["Minimum Stock"]
]
print(low_stock)
#grouping by supplier
print("\n\nPRODUCTS GROUPED BY SUPPLIER")
for supplier, group in low_stock.groupby("Supplier Name"):

    print(f"\nSupplier: {supplier}")

    for product in group["Product Name"]:
        print(f" - {product}")
#obtaining the supplier emails from the sheet and cleaning the data
suppliers = pd.read_excel(
    "data/InventoryData.xlsx",
    sheet_name="Suppliers"
)
suppliers = suppliers.loc[:, ~suppliers.columns.str.contains('^Unnamed')]
print("\n\nSUPPLIER EMAILS")
print(suppliers)
#matching suppliers with their email
print("\n\nSUPPLIERS WITH EMAILS AND PRODUCTS TO REORDER")
for supplier, group in low_stock.groupby("Supplier Name"):

    supplier_row = suppliers[
        suppliers["Supplier Name"] == supplier
    ]

    if not supplier_row.empty:
        email = supplier_row.iloc[0]["Email"]
    else:
        email = "Email Not Found"

    print(f"\nSupplier: {supplier}")
    print(f"Email: {email}")

    print("Products:")

    for product in group["Product Name"]:
        print(f" - {product}")
#sales data
sales = pd.read_excel(
    "data/InventoryData.xlsx",
    sheet_name="Sales Data"
)
sales = sales.loc[:, ~sales.columns.str.contains('^Unnamed')]
print("\n\nSALES DATA")
print(sales.head())
print("\nColumns:")
print(sales.columns.tolist())
#calculate average monthly sales for smart reorder recommendation
print("\n\nAVERAGE MONTHLY SALES")
average_sales = (
    sales.groupby("Product Name")["Quantity Sold"]
    .mean()
    .reset_index()
)
average_sales.rename(
    columns={"Quantity Sold": "Average Monthly Sales"},
    inplace=True
)
print(average_sales.head())
#merges the top info and calculates the reorder qunatities
print("\n\nREORDER RECOMMENDATIONS")
recommendations = pd.merge(
    low_stock,
    average_sales,
    on="Product Name",
    how="left"
)
recommendations["Suggested Order Qty"] = (
    (1.5 * recommendations["Average Monthly Sales"])
    - recommendations["Current Stock"]
)

recommendations["Suggested Order Qty"] = (
    recommendations["Suggested Order Qty"]
    .round()
    .astype(int)
)
recommendations["Suggested Order Qty"] = (
    recommendations["Suggested Order Qty"]
    .clip(lower=0)
)
print(
    recommendations[
        [
            "Product Name",
            "Current Stock",
            "Average Monthly Sales",
            "Suggested Order Qty"
        ]
    ].to_string(index=False)
)