
import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path


# ======================================
# 1. PAGE CONFIGURATION
# ======================================

st.set_page_config(
    page_title="Supermarket Sales Dashboard",
    page_icon="🛒",
    layout="wide"
)


# ======================================
# 2. PROFESSIONAL DARK DESIGN
# ======================================

st.markdown("""
<style>

/* MAIN BACKGROUND */

[data-testid="stAppViewContainer"] {
    background-color: #F3F5F8;
}

[data-testid="stHeader"] {
    background-color: #F3F5F8;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* MAIN TITLE */

h1 {
    color: #172B45 !important;
    font-size: 34px !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #203750 !important;
    font-weight: 700 !important;
}

/* SIDEBAR - DARK NAVY */

[data-testid="stSidebar"] {
    background-color: #172B45;
    border-right: 1px solid #263F5C;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {
    color: #F1F5F9 !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #FFFFFF;
    border-radius: 8px;
}

/* SIDEBAR DATE INPUT */

[data-testid="stSidebar"] input {
    background-color: #FFFFFF;
    color: #172B45;
    border-radius: 7px;
}

/* KPI CARDS */

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 22px 20px;
    border-radius: 12px;
    border: 1px solid #DDE5ED;
    border-left: 4px solid #0F8B8D;
    box-shadow: 0 4px 12px rgba(23, 43, 69, 0.07);
    min-height: 120px;
}

[data-testid="stMetricLabel"] {
    color: #64748B !important;
    font-size: 14px;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #172B45 !important;
    font-size: 26px !important;
    font-weight: 800 !important;
}

/* CHART CONTAINERS */

[data-testid="stPlotlyChart"] {
    background-color: #FFFFFF;
    border-radius: 12px;
    border: 1px solid #DDE5ED;
    padding: 10px;
    box-shadow: 0 3px 12px rgba(23, 43, 69, 0.05);
}

/* DATAFRAME */

[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
    border-radius: 10px;
    border: 1px solid #DDE5ED;
}

/* DOWNLOAD BUTTON */

[data-testid="stDownloadButton"] button {
    background-color: #0F7778;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 600;
}

[data-testid="stDownloadButton"] button:hover {
    background-color: #095C60;
    color: #FFFFFF;
}

/* DIVIDERS */

hr {
    border-color: #D8E1EA;
    margin-top: 24px;
    margin-bottom: 24px;
}

/* CAPTIONS */

.stCaption {
    color: #64748B;
}

/* FOOTER */

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ======================================
# 3. LOAD CLEANED DATASET
# ======================================

PROJECT_DIR = Path(__file__).resolve().parent

possible_paths = [
    PROJECT_DIR / "data" / "supermarket_sales_clean.csv",
    PROJECT_DIR / "notebooks" / "data" / "supermarket_sales_clean.csv",
    PROJECT_DIR / "data" / "processed" / "supermarket_sales_clean.csv"
]

DATA_PATH = next(
    (path for path in possible_paths if path.is_file()),
    None
)


if DATA_PATH is None:

    st.error("Cleaned dataset not found!")

    st.write("CSV files found in project:")

    st.write([
        str(path.relative_to(PROJECT_DIR))
        for path in PROJECT_DIR.rglob("*.csv")
        if ".venv" not in path.parts
    ])

    st.stop()


@st.cache_data
def load_data(path):

    data = pd.read_csv(path)

    data.columns = data.columns.str.strip()

    data["Date"] = pd.to_datetime(
        data["Date"],
        errors="coerce"
    )

    return data


try:

    df = load_data(str(DATA_PATH))

except Exception as error:

    st.error(f"Data loading error: {error}")
    st.stop()


df = df.dropna(subset=["Date"]).copy()

if df.empty:

    st.error("No valid records available.")
    st.stop()


# ======================================
# 4. DASHBOARD TITLE
# ======================================

st.title("🛒 Supermarket Sales Dashboard")

st.caption(
    "Sales performance and customer behavior analysis"
)

st.divider()


# ======================================
# 5. SIDEBAR FILTERS
# ======================================

st.sidebar.title("Dashboard Filters")

st.sidebar.caption(
    "Explore supermarket sales data"
)


def add_filter(column, label):

    options = sorted(
        df[column].dropna().unique().tolist()
    )

    return st.sidebar.selectbox(
        label,
        ["All"] + options
    )


selected_city = add_filter(
    "City", "Select City"
)

selected_branch = add_filter(
    "Branch", "Select Branch"
)

selected_product = add_filter(
    "Product line", "Select Product Line"
)

selected_customer = add_filter(
    "Customer type", "Select Customer Type"
)

selected_gender = add_filter(
    "Gender", "Select Gender"
)

selected_payment = add_filter(
    "Payment", "Select Payment Method"
)


# Date filter

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# ======================================
# 6. APPLY FILTERS
# ======================================

filtered_df = df.copy()

filters = {
    "City": selected_city,
    "Branch": selected_branch,
    "Product line": selected_product,
    "Customer type": selected_customer,
    "Gender": selected_gender,
    "Payment": selected_payment
}


for column, selected_value in filters.items():

    if selected_value != "All":

        filtered_df = filtered_df[
            filtered_df[column] == selected_value
        ]


# Apply date filter

if isinstance(date_range, (tuple, list)):

    if len(date_range) == 2:

        start_date, end_date = date_range

    else:

        start_date = end_date = date_range[0]

else:

    start_date = end_date = date_range


filtered_df = filtered_df[
    filtered_df["Date"].dt.date.between(
        start_date,
        end_date
    )
]


if filtered_df.empty:

    st.warning(
        "No records found for the selected filters."
    )

    st.stop()


# ======================================
# 7. KPI CARDS
# ======================================

st.subheader("Sales Performance Overview")

total_revenue = filtered_df["Total"].sum()

total_transactions = (
    filtered_df["Invoice ID"].nunique()
)

average_transaction = filtered_df["Total"].mean()

average_rating = filtered_df["Rating"].mean()


col1, col2, col3, col4 = st.columns(4)


col1.metric(
    "Total Sales",
    f"{total_revenue:,.2f}"
)

col2.metric(
    "Total Transactions",
    f"{total_transactions:,}"
)

col3.metric(
    "Average Transaction",
    f"{average_transaction:,.2f}"
)

col4.metric(
    "Average Customer Rating",
    f"{average_rating:.2f}/10"
    if pd.notna(average_rating)
    else "N/A"
)


st.divider()


# ======================================
# 8. REVENUE BY CITY
# ======================================

st.subheader("Revenue by City")


city_sales = (
    filtered_df.groupby(
        "City",
        as_index=False
    )["Total"]
    .sum()
    .sort_values("Total", ascending=False)
)


fig_city = px.bar(
    city_sales,
    x="City",
    y="Total",
    title="Total Sales by City",
    labels={
        "City": "City",
        "Total": "Total Sales"
    },
    text_auto=".2s",
    color_discrete_sequence=["#173B60"],
    template="plotly_white"
)

fig_city.update_layout(
    paper_bgcolor="white",
    plot_bgcolor="white",
    font_color="#26384B",
    title_font_color="#172B45",
    margin=dict(l=25, r=25, t=60, b=35)
)

st.plotly_chart(
    fig_city,
    use_container_width=True
)


st.divider()


# ======================================
# 9. REVENUE BY PRODUCT LINE
# ======================================

st.subheader("Revenue by Product Line")


product_sales = (
    filtered_df.groupby(
        "Product line",
        as_index=False
    )["Total"]
    .sum()
    .sort_values("Total", ascending=True)
)


fig_product = px.bar(
    product_sales,
    x="Total",
    y="Product line",
    orientation="h",
    title="Sales by Product Line",
    labels={
        "Total": "Total Sales",
        "Product line": "Product Line"
    },
    text_auto=".2s",
    color_discrete_sequence=["#0F8B8D"],
    template="plotly_white"
)

fig_product.update_layout(
    paper_bgcolor="white",
    plot_bgcolor="white",
    font_color="#26384B",
    title_font_color="#172B45",
    margin=dict(l=25, r=25, t=60, b=35)
)

st.plotly_chart(
    fig_product,
    use_container_width=True
)


st.divider()


# ======================================
# 10. PAYMENT METHODS
# ======================================

st.subheader("Payment Methods Distribution")


payment_counts = (
    filtered_df["Payment"]
    .value_counts()
    .reset_index()
)

payment_counts.columns = [
    "Payment",
    "Transactions"
]


fig_payment = px.pie(
    payment_counts,
    names="Payment",
    values="Transactions",
    title="Customer Payment Preferences",
    hole=0.48,
    color_discrete_sequence=[
        "#173B60",
        "#0F8B8D",
        "#A8B7C8"
    ],
    template="plotly_white"
)

fig_payment.update_layout(
    paper_bgcolor="white",
    font_color="#26384B",
    title_font_color="#172B45",
    margin=dict(l=25, r=25, t=60, b=35)
)

st.plotly_chart(
    fig_payment,
    use_container_width=True
)


st.divider()


# ======================================
# 11. MONTHLY SALES TREND
# ======================================

st.subheader("Monthly Sales Trend")


monthly_data = filtered_df.copy()

monthly_data["Month"] = (
    monthly_data["Date"]
    .dt.to_period("M")
    .astype(str)
)


monthly_sales = (
    monthly_data.groupby(
        "Month",
        as_index=False
    )["Total"]
    .sum()
)


fig_monthly = px.line(
    monthly_sales,
    x="Month",
    y="Total",
    markers=True,
    title="Monthly Sales Trend",
    labels={
        "Month": "Month",
        "Total": "Total Sales"
    },
    color_discrete_sequence=["#0F8B8D"],
    template="plotly_white"
)

fig_monthly.update_traces(
    line=dict(width=3),
    marker=dict(size=9)
)

fig_monthly.update_layout(
    paper_bgcolor="white",
    plot_bgcolor="white",
    font_color="#26384B",
    title_font_color="#172B45",
    margin=dict(l=25, r=25, t=60, b=35)
)

st.plotly_chart(
    fig_monthly,
    use_container_width=True
)


st.divider()


# ======================================
# 12. CUSTOMER SATISFACTION
# ======================================

st.subheader("Customer Satisfaction by Branch")


branch_rating = (
    filtered_df.groupby(
        "Branch",
        as_index=False
    )["Rating"]
    .mean()
)


fig_rating = px.bar(
    branch_rating,
    x="Branch",
    y="Rating",
    title="Average Customer Rating by Branch",
    labels={
        "Branch": "Branch",
        "Rating": "Average Rating"
    },
    range_y=[0, 10],
    text_auto=".2f",
    color_discrete_sequence=["#173B60"],
    template="plotly_white"
)

fig_rating.update_layout(
    paper_bgcolor="white",
    plot_bgcolor="white",
    font_color="#26384B",
    title_font_color="#172B45",
    margin=dict(l=25, r=25, t=60, b=35)
)

st.plotly_chart(
    fig_rating,
    use_container_width=True
)


st.divider()


# ======================================
# 13. SALES RECORDS
# ======================================

st.subheader("Sales Records")

st.write(
    f"Showing {len(filtered_df):,} records."
)

st.dataframe(
    filtered_df,
    use_container_width=True
)


# ======================================
# 14. DOWNLOAD FILTERED DATA
# ======================================

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")


st.download_button(
    label="Download Filtered Dataset",
    data=csv_data,
    file_name="filtered_supermarket_sales.csv",
    mime="text/csv"
)


# ======================================
# 15. FOOTER
# ======================================

st.divider()

st.caption(
    "Supermarket Sales Analysis | "
    "Python | Pandas | Plotly | Streamlit"
)
