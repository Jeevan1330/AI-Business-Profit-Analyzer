import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AI Business Profit Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. THEME COLORS
# =====================================================

WINE = "#5B3038"
DARK_WINE = "#43232D"
TEAL = "#356B68"
DARK_TEAL = "#244F4D"
TERRACOTTA = "#C6533D"
CRIMSON = "#922F3C"
GOLD = "#E5C17B"
WHITE = "#FFFFFF"

CHART_COLORS = [
    GOLD, TERRACOTTA, CRIMSON,
    "#69A39A", "#E99A70", "#B58D65"
]

# =====================================================
# 3. COMPLETE UI STYLING
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg,#43232D,#5B3038,#683943);
}

/* Main alignment */
section.main > div.block-container {
    max-width: 1600px;
    width: 100%;
    padding: 1.3rem 2rem 2rem 2rem;
}

/* Top toolbar - remove white background */
header[data-testid="stHeader"],
div[data-testid="stToolbar"] {
    background: linear-gradient(90deg,#43232D,#356B68) !important;
}

header[data-testid="stHeader"] {
    border-bottom: 1px solid #E5C17B !important;
}

header[data-testid="stHeader"] *,
div[data-testid="stToolbar"] * {
    color: #FFFFFF !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    min-width: 285px !important;
    max-width: 285px !important;
    background: linear-gradient(180deg,#321C29,#43232D,#244F4D);
    border-right: 1px solid #E5C17B;
}

section[data-testid="stSidebar"] > div {
    padding: 1rem 1rem 1.5rem 1rem;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

section[data-testid="stSidebar"] label {
    color: #FFFFFF !important;
    font-weight: 800 !important;
    font-size: 13px !important;
}

/* Main headings */
h1, h2, h3, h4 {
    color: #FFFFFF !important;
    font-weight: 900 !important;
}

p, li {
    color: #F5E8CF;
}

/* Sidebar brand */
.sidebar-brand {
    background: linear-gradient(135deg,#356B68,#244F4D);
    border: 1px solid #E5C17B;
    border-radius: 15px;
    padding: 19px 12px;
    text-align: center;
    margin-bottom: 18px;
}

.sidebar-brand-title {
    color: #FFFFFF !important;
    font-size: 19px;
    font-weight: 900;
}

.sidebar-brand-sub {
    color: #FFE5A8 !important;
    font-size: 12px;
    font-weight: 800;
    margin-top: 6px;
    letter-spacing: .8px;
}

/* Sidebar navigation */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 7px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(53,107,104,.35);
    border: 1px solid rgba(229,193,123,.25);
    border-radius: 9px;
    padding: 8px 10px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #356B68;
    border-color: #E5C17B;
}

/* Sidebar section labels */
.sidebar-section {
    color: #FFE5A8 !important;
    font-size: 13px;
    font-weight: 900;
    letter-spacing: 1px;
    margin: 16px 0 9px 0;
}

/* =====================================================
   REPORTING PERIOD DATE PICKER  (single, final block)
   -----------------------------------------------------
   Streamlit changed the date input DOM between versions:
   * 1.56 and older : a real <input data-testid="stDateInputField">
                      (BaseWeb component)
   * 1.68 and newer : BaseWeb was removed. The field is a <div
                      data-testid="stDateInputField"> made of
                      separate "spinbutton" segments (year / month /
                      day) plus a calendar button.
   The old rule  "section[data-testid=stSidebar] * {color:#fff}"
   made every segment white, and the old selectors only matched
   <input>, so nothing could override it on 1.68.
   The rules below use data-testid selectors (present in both
   versions) and target the segments and their children too.
   ===================================================== */

/* 1.56: real input */
section[data-testid="stSidebar"] input[data-testid="stDateInputField"],
section[data-testid="stSidebar"] [data-testid="stDateInput"] input {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: #24313A !important;
    -webkit-text-fill-color: #24313A !important;
    border: 2px solid #E5C17B !important;
    border-radius: 9px !important;
    font-weight: 900 !important;
    font-size: 14px !important;
    min-height: 42px !important;
    opacity: 1 !important;
    caret-color: #24313A !important;
}

/* 1.68+: segmented field box */
section[data-testid="stSidebar"] div[data-testid="stDateInputField"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    border: 2px solid #E5C17B !important;
    border-radius: 9px !important;
    min-height: 42px !important;
    box-sizing: border-box !important;
}

/* 1.68+: every piece of text / separator / icon inside the field */
section[data-testid="stSidebar"] [data-testid="stDateInputField"],
section[data-testid="stSidebar"] [data-testid="stDateInputField"] *,
section[data-testid="stSidebar"] [data-testid="stDateInputFieldsScroller"],
section[data-testid="stSidebar"] [data-testid="stDateInputFieldsScroller"] *,
section[data-testid="stSidebar"] [data-testid="stDateInputCalendarButton"],
section[data-testid="stSidebar"] [data-testid="stDateInputCalendarButton"] *,
section[data-testid="stSidebar"] [data-testid="stDateInputClearButton"],
section[data-testid="stSidebar"] [data-testid="stDateInputClearButton"] * {
    color: #24313A !important;
    -webkit-text-fill-color: #24313A !important;
    fill: #24313A !important;
    opacity: 1 !important;
    font-weight: 900 !important;
    text-shadow: none !important;
}

/* Empty / placeholder segments (for example "YYYY") */
section[data-testid="stSidebar"] [data-testid="stDateInputField"] [data-placeholder="true"],
section[data-testid="stSidebar"] [data-testid="stDateInput"] input::placeholder {
    color: #52616B !important;
    -webkit-text-fill-color: #52616B !important;
    opacity: 1 !important;
}

/* Focused state: gold highlight on the segment being edited, text stays dark */
section[data-testid="stSidebar"] [data-testid="stDateInputField"] [role="spinbutton"]:focus,
section[data-testid="stSidebar"] [data-testid="stDateInputField"] [role="spinbutton"]:focus-visible {
    background: #E5C17B !important;
    color: #24313A !important;
    -webkit-text-fill-color: #24313A !important;
    border-radius: 4px !important;
    outline: none !important;
}

section[data-testid="stSidebar"] div[data-testid="stDateInputField"]:focus-within {
    border-color: #C6533D !important;
    box-shadow: 0 0 0 2px rgba(229,193,123,.55) !important;
}

/* Calendar icon (both versions) */
section[data-testid="stSidebar"] [data-testid="stDateInput"] svg,
section[data-testid="stSidebar"] [data-testid="stDateInput"] button,
section[data-testid="stSidebar"] [data-testid="stDateInput"] button svg {
    color: #24313A !important;
    fill: #24313A !important;
    opacity: 1 !important;
}

/* Multiselect (Streamlit 1.56 / BaseWeb) */
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background: #244F4D !important;
    border: 1.5px solid #E5C17B !important;
    border-radius: 9px !important;
    min-height: 42px !important;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] * {
    color: #FFFFFF !important;
    font-weight: 800 !important;
}

section[data-testid="stSidebar"] span[data-baseweb="tag"] {
    background: #C6533D !important;
    border: 1px solid #E5C17B !important;
    border-radius: 6px !important;
}

section[data-testid="stSidebar"] span[data-baseweb="tag"] * {
    color: #FFFFFF !important;
    font-weight: 900 !important;
}

div[data-baseweb="popover"] {
    background: #244F4D !important;
}

div[data-baseweb="popover"] li {
    background: #244F4D !important;
    color: #FFFFFF !important;
    font-weight: 800 !important;
}

div[data-baseweb="popover"] li:hover {
    background: #C6533D !important;
}

/* Multiselect (Streamlit 1.68+, no BaseWeb): same look, data-testid selectors */
section[data-testid="stSidebar"] [data-testid="stMultiSelect"] div:has(> [data-testid="stMultiSelectTagsContainer"]) {
    background: #244F4D !important;
    border: 1.5px solid #E5C17B !important;
    border-radius: 9px !important;
}

[data-testid="stMultiSelectDropdown"],
[data-testid="stSelectboxVirtualDropdown"] {
    background: #244F4D !important;
}

[data-testid="stMultiSelectDropdown"] *,
[data-testid="stSelectboxVirtualDropdown"] * {
    color: #FFFFFF !important;
    font-weight: 800 !important;
}

/* Upload box - force colored background */
section[data-testid="stSidebar"] div[data-testid="stFileUploader"],
section[data-testid="stSidebar"] div[data-testid="stFileUploader"] section,
section[data-testid="stSidebar"] div[data-testid="stFileUploaderDropzone"] {
    background: #356B68 !important;
    background-color: #356B68 !important;
    border: 2px dashed #E5C17B !important;
    border-radius: 11px !important;
}

section[data-testid="stSidebar"] div[data-testid="stFileUploaderDropzone"] *,
section[data-testid="stSidebar"] div[data-testid="stFileUploader"] small,
section[data-testid="stSidebar"] div[data-testid="stFileUploader"] span {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-weight: 800 !important;
}

/* Browse file button */
section[data-testid="stSidebar"] div[data-testid="stFileUploader"] button,
section[data-testid="stSidebar"] div[data-testid="stFileUploaderDropzone"] button {
    background: #C6533D !important;
    background-color: #C6533D !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1.5px solid #E5C17B !important;
    border-radius: 8px !important;
    font-weight: 900 !important;
    box-shadow: none !important;
}

section[data-testid="stSidebar"] div[data-testid="stFileUploader"] button:hover {
    background: #E5C17B !important;
    color: #43232D !important;
    -webkit-text-fill-color: #43232D !important;
}

/* Header card */
.main-header {
    width: 100%;
    box-sizing: border-box;
    background: linear-gradient(105deg,#43232D,#5B3038,#356B68);
    border: 1px solid #E5C17B;
    border-radius: 17px;
    padding: 24px 27px;
    margin-bottom: 14px;
}

.main-header h1 {
    color: #FFFFFF !important;
    font-size: clamp(24px,2.5vw,38px);
    font-weight: 900 !important;
    margin: 0;
}

.main-header p {
    color: #FFE5A8 !important;
    font-size: 13px;
    font-weight: 900;
    margin-top: 10px;
}

/* KPI cards */
div[data-testid="stMetric"] {
    background: linear-gradient(145deg,#356B68,#244F4D);
    border: 1px solid #E5C17B;
    border-radius: 14px;
    padding: 16px 17px;
    min-height: 112px;
    box-shadow: 0 5px 16px rgba(0,0,0,.2);
}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p,
div[data-testid="stMetricLabel"] span {
    color: #FFE5A8 !important;
    -webkit-text-fill-color: #FFE5A8 !important;
    font-size: 13px !important;
    font-weight: 900 !important;
}

div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] div {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-size: clamp(22px,2vw,31px) !important;
    font-weight: 900 !important;
}

/* Charts */
div[data-testid="stPlotlyChart"] {
    background: #356B68;
    border: 1px solid #E5C17B;
    border-radius: 14px;
    padding: 7px;
    box-shadow: 0 5px 16px rgba(0,0,0,.18);
}

/* Alerts and information messages: high-contrast dark text */
div[data-testid="stAlert"] {
    background: #EAF2FF !important;
    background-color: #EAF2FF !important;
    border: 1.5px solid #E5C17B !important;
    border-radius: 10px !important;
}

div[data-testid="stAlert"] *,
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
    color: #24313A !important;
    -webkit-text-fill-color: #24313A !important;
    font-size: 15px !important;
    font-weight: 900 !important;
    opacity: 1 !important;
}

div[data-testid="stAlert"] svg {
    color: #24313A !important;
    fill: #24313A !important;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(90deg,#C6533D,#922F3C);
    color: #FFFFFF !important;
    border: 1px solid #E5C17B;
    border-radius: 9px;
    font-weight: 900;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #E5C17B;
    color: #43232D !important;
}

/* Tables */
div[data-testid="stDataFrame"] {
    border: 1px solid #E5C17B;
    border-radius: 11px;
    overflow: hidden;
}

/* Insight cards */
.insight-card {
    background: linear-gradient(110deg,#356B68,#244F4D);
    border: 1px solid #E5C17B;
    border-left: 5px solid #E5C17B;
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 12px;
    min-height: 88px;
}

.insight-label {
    color: #FFE5A8 !important;
    font-size: 11px;
    font-weight: 900;
    letter-spacing: .8px;
    margin-bottom: 7px;
}

.insight-value {
    color: #FFFFFF !important;
    font-size: 19px;
    font-weight: 900;
}

/* Recommendation cards */
.recommendation-card {
    background: linear-gradient(110deg,#244F4D,#356B68);
    border: 1px solid #E5C17B;
    border-radius: 11px;
    padding: 15px 17px;
    margin: 10px 0;
    display: flex;
    align-items: flex-start;
    gap: 13px;
}

.recommendation-number {
    background: #C6533D;
    color: #FFFFFF !important;
    min-width: 30px;
    height: 30px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
}

.recommendation-text {
    color: #FFFFFF !important;
    font-size: 14px;
    font-weight: 900;
    line-height: 1.6;
}

/* Footer */
.footer {
    background: linear-gradient(105deg,#43232D,#356B68);
    border: 1px solid #E5C17B;
    border-radius: 14px;
    text-align: center;
    padding: 20px;
    margin-top: 24px;
}

.footer h3 {
    color: #FFFFFF !important;
    font-weight: 900;
    margin: 0;
}

.footer p {
    color: #FFE5A8 !important;
    font-weight: 800;
    margin: 7px 0 0 0;
}

/* Clear, readable demo / client dataset banner */
.demo-banner {
    box-sizing: border-box;
    width: 100%;
    background: linear-gradient(90deg, #244F4D, #356B68);
    border: 1.5px solid #E5C17B;
    border-left: 6px solid #E5C17B;
    border-radius: 11px;
    padding: 13px 18px;
    margin: 14px 0 22px 0;
    color: #FFFFFF !important;
    font-size: 15px;
    font-weight: 800;
    line-height: 1.5;
    letter-spacing: .2px;
}

.demo-banner strong {
    color: #FFE5A8 !important;
    font-weight: 900;
}

hr {
    border-color: #A77B70;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 4. HELPER FUNCTIONS
# =====================================================

def money(value):
    return f"₹{value:,.0f}"


def style_chart(fig, height=350):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        margin=dict(l=35, r=25, t=55, b=45),
        paper_bgcolor=TEAL,
        plot_bgcolor=TEAL,
        font=dict(family="Arial", size=14, color=WHITE),
        hoverlabel=dict(
            bgcolor=DARK_WINE,
            bordercolor=GOLD,
            font=dict(color=WHITE, size=14)
        ),
        legend=dict(
            font=dict(size=13, color=WHITE),
            bgcolor="rgba(36,79,77,.85)"
        )
    )

    fig.update_xaxes(
        title_font=dict(size=15, color=WHITE),
        tickfont=dict(size=12, color=WHITE),
        gridcolor="rgba(255,255,255,.20)",
        linecolor=WHITE,
        linewidth=1.2,
        showline=True
    )

    fig.update_yaxes(
        title_font=dict(size=15, color=WHITE),
        tickfont=dict(size=12, color=WHITE),
        gridcolor="rgba(255,255,255,.20)",
        linecolor=WHITE,
        linewidth=1.2,
        showline=True
    )

    return fig


def make_gauge(value, title, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=max(0, min(float(value), 100)),
        number=dict(suffix="%", font=dict(size=32, color=WHITE)),
        title=dict(text=title, font=dict(size=14, color=WHITE)),
        gauge=dict(
            axis=dict(range=[0, 100], tickwidth=0),
            bar=dict(color=color, thickness=.28),
            bgcolor=DARK_TEAL,
            borderwidth=2,
            bordercolor=GOLD,
            steps=[
                dict(range=[0, 50], color=CRIMSON),
                dict(range=[50, 75], color=TERRACOTTA),
                dict(range=[75, 100], color=TEAL)
            ]
        )
    ))

    fig.update_layout(
        height=210,
        margin=dict(l=12, r=12, t=30, b=4),
        paper_bgcolor=WINE,
        font_color=WHITE
    )

    return fig


def show_insight(label, value, emoji):
    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-label">{emoji} {label}</div>
            <div class="insight-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_recommendation(number, message):
    st.markdown(
        f"""
        <div class="recommendation-card">
            <div class="recommendation-number">{number}</div>
            <div class="recommendation-text">{message}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def create_excel_report(
    sales_data,
    summary_data,
    category_data,
    product_data,
    inventory_data,
    recommendations_data
):
    buffer = BytesIO()

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        sales_data.to_excel(writer, sheet_name="Sales Data", index=False)
        summary_data.to_excel(writer, sheet_name="Business Summary", index=False)
        category_data.to_excel(writer, sheet_name="Category Analysis", index=False)
        product_data.to_excel(writer, sheet_name="Product Analysis", index=False)
        inventory_data.to_excel(writer, sheet_name="Inventory", index=False)
        recommendations_data.to_excel(writer, sheet_name="Recommendations", index=False)

    buffer.seek(0)
    return buffer


def create_pdf_report(
    start_date, end_date, revenue, gross_profit,
    expenses, net_profit, transactions, quantity,
    margin, recommendations
):
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()

    story = [
        Paragraph("AI Business Profit Analyzer", styles["Title"]),
        Spacer(1, 14),
        Paragraph("Business Performance Report", styles["Heading2"]),
        Spacer(1, 8),
        Paragraph(
            f"Report Period: {start_date} to {end_date}",
            styles["Normal"]
        ),
        Spacer(1, 18)
    ]

    rows = [
        ["Business Metric", "Value"],
        ["Revenue", money(revenue)],
        ["Gross Profit", money(gross_profit)],
        ["Expenses", money(expenses)],
        ["Net Profit", money(net_profit)],
        ["Transactions", str(transactions)],
        ["Units Sold", str(quantity)],
        ["Profit Margin", f"{margin:.2f}%"]
    ]

    table = Table(rows, colWidths=[250, 180])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#5B3038")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), .5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke)
    ]))

    story.extend([
        table,
        Spacer(1, 18),
        Paragraph("Business Recommendations", styles["Heading2"])
    ])

    for item in recommendations:
        story.extend([
            Paragraph(item, styles["Normal"]),
            Spacer(1, 7)
        ])

    document.build(story)
    buffer.seek(0)
    return buffer


# =====================================================
# 5. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.markdown("""
<div class="sidebar-brand">
    <div class="sidebar-brand-title">🏪 BUSINESS AI</div>
    <div class="sidebar-brand-sub">PROFIT INTELLIGENCE</div>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Sales Analytics",
        "Product Analysis",
        "Inventory",
        "Business Insights",
        "Download Reports",
        "Data Quality"
    ]
)

st.sidebar.markdown(
    '<div class="sidebar-section">📁 UPLOAD BUSINESS DATA</div>',
    unsafe_allow_html=True
)

uploaded_file = st.sidebar.file_uploader(
    "Upload Sales CSV / Excel",
    type=["csv", "xlsx"]
)


# =====================================================
# 6. LOAD SALES DATA
# =====================================================

if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            sales = pd.read_csv(uploaded_file)
        else:
            sales = pd.read_excel(uploaded_file)

        st.sidebar.success("Client file uploaded!")

    except Exception as error:
        st.error(f"File reading error: {error}")
        st.stop()

else:
    try:
        sales = pd.read_csv(
            "data/processed/final_sales_analysis.csv"
        )
        st.sidebar.info("Demo dataset active.")

    except FileNotFoundError:
        st.error("Demo dataset not found. Check data/processed folder.")
        st.stop()


# =====================================================
# 7. DATA VALIDATION AND CLEANING
# =====================================================

required_columns = [
    "Date", "Product", "Category",
    "Quantity", "Selling_Price", "Cost_Price"
]

missing_columns = [
    col for col in required_columns if col not in sales.columns
]

if missing_columns:
    st.error("Missing required columns: " + ", ".join(missing_columns))
    st.stop()

original_records = len(sales)
missing_values = int(sales.isnull().sum().sum())
duplicate_records = int(sales.duplicated().sum())

sales["Date"] = pd.to_datetime(
    sales["Date"],
    errors="coerce"
)

for col in ["Quantity", "Selling_Price", "Cost_Price"]:
    sales[col] = pd.to_numeric(sales[col], errors="coerce")

invalid_dates = int(sales["Date"].isnull().sum())

invalid_numeric = int(
    sales[["Quantity", "Selling_Price", "Cost_Price"]]
    .isnull().any(axis=1).sum()
)

negative_records = int((
    (sales["Quantity"] < 0) |
    (sales["Selling_Price"] < 0) |
    (sales["Cost_Price"] < 0)
).sum())

zero_quantity = int((sales["Quantity"] == 0).sum())

sales = sales.drop_duplicates()
sales = sales.dropna(subset=required_columns)

sales = sales[
    (sales["Quantity"] > 0) &
    (sales["Selling_Price"] >= 0) &
    (sales["Cost_Price"] >= 0)
].copy()

cleaned_records = len(sales)
removed_records = original_records - cleaned_records

if sales.empty:
    st.error("No valid records after cleaning.")
    st.stop()

if "Transaction_ID" not in sales.columns:
    sales["Transaction_ID"] = [
        f"TXN{i+1:05d}" for i in range(len(sales))
    ]

if "Payment_Method" not in sales.columns:
    sales["Payment_Method"] = "Unknown"

sales["Revenue"] = sales["Quantity"] * sales["Selling_Price"]
sales["Product_Cost"] = sales["Quantity"] * sales["Cost_Price"]
sales["Gross_Profit"] = sales["Revenue"] - sales["Product_Cost"]


# =====================================================
# 8. EXPENSE DATA
# =====================================================

try:
    monthly_profit = pd.read_csv(
        "data/processed/monthly_profit_report.csv"
    )

    monthly_profit["Month"] = pd.to_datetime(
        monthly_profit["Month"].astype(str),
        errors="coerce"
    ).dt.to_period("M")

    monthly_profit["Total_Expenses"] = pd.to_numeric(
        monthly_profit["Total_Expenses"],
        errors="coerce"
    ).fillna(0)

except FileNotFoundError:
    monthly_profit = pd.DataFrame({
        "Month": [],
        "Total_Expenses": []
    })


# =====================================================
# 9. MAIN HEADER
# =====================================================

st.markdown("""
<div class="main-header">
    <h1>📊 AI BUSINESS PROFIT ANALYZER</h1>
    <p>
        SMART RETAIL INTELLIGENCE |
        SALES | PROFIT | INVENTORY
    </p>
</div>
""", unsafe_allow_html=True)

if uploaded_file is not None:
    st.markdown(
        f'<div class="demo-banner"><strong>CLIENT DATA</strong> &nbsp;|&nbsp; '
        f'Currently analyzing: {uploaded_file.name}</div>',
        unsafe_allow_html=True
    )
else:
    st.markdown(
        '<div class="demo-banner"><strong>DEMO VERSION</strong> &nbsp;|&nbsp; '
        'Sample supermarket sales data is being used for demonstration. '
        'Upload your business CSV or Excel file to analyze your own data.</div>',
        unsafe_allow_html=True
    )


# =====================================================
# 10. DASHBOARD FILTERS
# =====================================================

st.sidebar.markdown(
    '<div class="sidebar-section">🎛️ DASHBOARD FILTERS</div>',
    unsafe_allow_html=True
)

minimum_date = sales["Date"].min().date()
maximum_date = sales["Date"].max().date()

date_range = st.sidebar.date_input(
    "REPORTING PERIOD",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date,
    format="YYYY/MM/DD"
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = minimum_date, maximum_date

category_options = sorted(
    sales["Category"].dropna().unique().tolist()
)

selected_categories = st.sidebar.multiselect(
    "SELECT CATEGORIES",
    category_options,
    default=category_options
)

payment_options = sorted(
    sales["Payment_Method"].dropna().unique().tolist()
)

selected_payments = st.sidebar.multiselect(
    "PAYMENT METHODS",
    payment_options,
    default=payment_options
)

if not selected_categories or not selected_payments:
    st.warning("Select at least one category and payment method.")
    st.stop()

filtered_sales = sales[
    (sales["Date"].dt.date >= start_date) &
    (sales["Date"].dt.date <= end_date) &
    (sales["Category"].isin(selected_categories)) &
    (sales["Payment_Method"].isin(selected_payments))
].copy()


# =====================================================
# 11. EXPENSES AND KPIs
# =====================================================

selected_months = pd.period_range(
    start=start_date.strftime("%Y-%m"),
    end=end_date.strftime("%Y-%m"),
    freq="M"
)

if not monthly_profit.empty:
    filtered_expenses = monthly_profit[
        monthly_profit["Month"].isin(selected_months)
    ]["Total_Expenses"].sum()
else:
    filtered_expenses = 0

total_revenue = filtered_sales["Revenue"].sum()
total_gross_profit = filtered_sales["Gross_Profit"].sum()
net_profit = total_gross_profit - filtered_expenses

total_transactions = len(filtered_sales)
total_quantity = filtered_sales["Quantity"].sum()

profit_margin = (
    total_gross_profit / total_revenue * 100
    if total_revenue > 0 else 0
)

average_transaction = (
    total_revenue / total_transactions
    if total_transactions > 0 else 0
)


# =====================================================
# 12. ANALYSIS DATAFRAMES
# =====================================================

if not filtered_sales.empty:

    monthly_sales = filtered_sales.groupby(
        filtered_sales["Date"].dt.to_period("M")
    )["Revenue"].sum().reset_index()

    monthly_sales["Month"] = monthly_sales["Date"].astype(str)

    daily_sales = filtered_sales.groupby(
        filtered_sales["Date"].dt.date
    )["Revenue"].sum().reset_index()

    category_sales = filtered_sales.groupby("Category").agg(
        Revenue=("Revenue", "sum"),
        Gross_Profit=("Gross_Profit", "sum"),
        Units_Sold=("Quantity", "sum")
    ).reset_index().sort_values("Revenue", ascending=False)

    product_analysis = filtered_sales.groupby("Product").agg(
        Revenue=("Revenue", "sum"),
        Gross_Profit=("Gross_Profit", "sum"),
        Units_Sold=("Quantity", "sum"),
        Product_Cost=("Product_Cost", "sum")
    ).reset_index()

    product_analysis["Profit_Margin"] = (
        product_analysis["Gross_Profit"] /
        product_analysis["Revenue"].replace(0, pd.NA) * 100
    ).fillna(0)

    product_analysis = product_analysis.sort_values(
        "Gross_Profit",
        ascending=False
    )

    payment_analysis = filtered_sales.groupby("Payment_Method").agg(
        Transactions=("Transaction_ID", "count"),
        Revenue=("Revenue", "sum")
    ).reset_index()

else:
    monthly_sales = pd.DataFrame(columns=["Month", "Revenue"])
    daily_sales = pd.DataFrame(columns=["Date", "Revenue"])

    category_sales = pd.DataFrame(columns=[
        "Category", "Revenue", "Gross_Profit", "Units_Sold"
    ])

    product_analysis = pd.DataFrame(columns=[
        "Product", "Revenue", "Gross_Profit",
        "Units_Sold", "Product_Cost", "Profit_Margin"
    ])

    payment_analysis = pd.DataFrame(columns=[
        "Payment_Method", "Transactions", "Revenue"
    ])


# =====================================================
# 13. INVENTORY ESTIMATE
# =====================================================

inventory_records = []

if not filtered_sales.empty:

    product_quantities = filtered_sales.groupby(
        "Product"
    )["Quantity"].sum()

    for product in sorted(sales["Product"].dropna().unique()):

        stock_key = f"stock_{product}"
        opening_stock = st.session_state.get(stock_key, 100)

        sold = int(product_quantities.get(product, 0))
        remaining = opening_stock - sold

        inventory_records.append({
            "Product": product,
            "Opening_Stock": opening_stock,
            "Units_Sold": sold,
            "Remaining_Stock": remaining,
            "Stock_Status": (
                "Low Stock" if remaining <= 10 else "Available"
            )
        })

inventory_df = pd.DataFrame(inventory_records)

if inventory_df.empty:
    inventory_df = pd.DataFrame(columns=[
        "Product", "Opening_Stock", "Units_Sold",
        "Remaining_Stock", "Stock_Status"
    ])


# =====================================================
# 14. BUSINESS RECOMMENDATIONS
# =====================================================

recommendations = []

if not filtered_sales.empty:

    if net_profit < 0:
        recommendations.append(
            "Review operating expenses and product pricing because calculated net profit is negative."
        )
    else:
        recommendations.append(
            "The business has positive calculated net profit. Continue monitoring monthly performance."
        )

    best_product = product_analysis.iloc[0]

    slow_product = product_analysis.sort_values(
        "Units_Sold"
    ).iloc[0]

    recommendations.append(
        f"Monitor availability of {best_product['Product']}, which has the highest gross profit."
    )

    recommendations.append(
        f"Review demand for {slow_product['Product']}, which has the lowest quantity sold."
    )

    low_stock = inventory_df[
        inventory_df["Stock_Status"] == "Low Stock"
    ]

    if not low_stock.empty:
        recommendations.append(
            "Review low-stock products before placing new orders."
        )

    if profit_margin < 15:
        recommendations.append(
            "Gross profit margin is below the demo 15% threshold. Review product costs and selling prices."
        )


# =====================================================
# 15. DASHBOARD PAGE
# =====================================================

if page == "Dashboard":

    st.markdown("## BUSINESS PERFORMANCE OVERVIEW")

    if filtered_sales.empty:
        st.warning("No sales data for selected filters.")

    else:

        # KPI ROW 1
        k1, k2, k3, k4 = st.columns(4, gap="medium")

        k1.metric("💰 REVENUE", money(total_revenue))
        k2.metric("📈 GROSS PROFIT", money(total_gross_profit))
        k3.metric("⚙️ EXPENSES", money(filtered_expenses))
        k4.metric("🏆 NET PROFIT", money(net_profit))

        # KPI ROW 2
        k5, k6, k7, k8 = st.columns(4, gap="medium")

        k5.metric("TRANSACTIONS", f"{total_transactions:,}")
        k6.metric("UNITS SOLD", f"{total_quantity:,.0f}")
        k7.metric("PROFIT MARGIN", f"{profit_margin:.2f}%")
        k8.metric("AVG. TRANSACTION", money(average_transaction))

        st.divider()

        # PERFORMANCE GAUGES
        st.markdown("## 🎯 BUSINESS PERFORMANCE SCORES")

        g1, g2, g3 = st.columns(3, gap="medium")

        profit_score = max(0, min(100, profit_margin * 2))
        sales_score = max(0, min(100, total_transactions / 5))
        overall_score = (profit_score + sales_score) / 2

        with g1:
            st.plotly_chart(
                make_gauge(overall_score, "Overall Performance", TERRACOTTA),
                width="stretch"
            )

        with g2:
            st.plotly_chart(
                make_gauge(profit_score, "Profit Score", GOLD),
                width="stretch"
            )

        with g3:
            st.plotly_chart(
                make_gauge(sales_score, "Sales Score", TERRACOTTA),
                width="stretch"
            )

        st.caption(
            "Illustrative dashboard scores, not industry-standard ratings."
        )

        st.divider()

        # MONTHLY SALES TREND
        st.markdown("## 📈 MONTHLY SALES PERFORMANCE")

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=monthly_sales["Month"],
            y=monthly_sales["Revenue"],
            name="Revenue",
            mode="lines+markers+text",
            line=dict(color=GOLD, width=4, shape="spline"),
            marker=dict(
                size=10,
                color=TERRACOTTA,
                line=dict(color=WHITE, width=1.5)
            ),
            text=[
                f"₹{v:,.0f}" for v in monthly_sales["Revenue"]
            ],
            textposition="top center",
            textfont=dict(size=13, color=WHITE),
            fill="tozeroy",
            fillcolor="rgba(229,193,123,.15)"
        ))

        fig.update_layout(
            hovermode="x unified",
            yaxis_title="Revenue (₹)",
            xaxis_title="Month"
        )

        style_chart(fig, 380)
        st.plotly_chart(fig, width="stretch")

        # PRODUCT AND CATEGORY CHARTS
        left, right = st.columns(2, gap="large")

        with left:

            st.markdown("### 🛍️ SALES BY PRODUCT")

            top_products = product_analysis.head(5).copy()

            fig_product = px.bar(
                top_products,
                x="Product",
                y="Revenue",
                color="Product",
                text="Revenue",
                color_discrete_sequence=CHART_COLORS
            )

            fig_product.update_traces(
                texttemplate="₹%{text:,.0f}",
                textposition="outside",
                textfont=dict(size=14, color=WHITE),
                marker_line=dict(color=WHITE, width=1.2)
            )

            fig_product.update_yaxes(rangemode="tozero")
            style_chart(fig_product, 370)

            st.plotly_chart(fig_product, width="stretch")

        with right:

            st.markdown("### 🍩 CATEGORY SALES SPLIT")

            fig_category = px.pie(
                category_sales,
                names="Category",
                values="Revenue",
                hole=.55,
                color_discrete_sequence=CHART_COLORS
            )

            fig_category.update_traces(
                textposition="inside",
                textinfo="percent+label",
                textfont=dict(size=13, color=WHITE),
                marker=dict(line=dict(color=DARK_WINE, width=2)),
                pull=.02
            )

            style_chart(fig_category, 370)
            st.plotly_chart(fig_category, width="stretch")

        # PAYMENT AND PROFIT CHARTS
        left, right = st.columns(2, gap="large")

        with left:

            st.markdown("### 💳 PAYMENT DISTRIBUTION")

            fig_payment = px.pie(
                payment_analysis,
                names="Payment_Method",
                values="Transactions",
                hole=.55,
                color_discrete_sequence=CHART_COLORS
            )

            fig_payment.update_traces(
                textposition="inside",
                textinfo="percent+label",
                textfont=dict(size=13, color=WHITE),
                marker=dict(line=dict(color=DARK_WINE, width=2)),
                pull=.02
            )

            style_chart(fig_payment, 370)
            st.plotly_chart(fig_payment, width="stretch")

        with right:

            st.markdown("### 💹 PRODUCT PROFIT COMPARISON")

            top_profit = product_analysis.head(6).copy()

            fig_profit = px.bar(
                top_profit,
                x="Product",
                y="Gross_Profit",
                color="Gross_Profit",
                text="Gross_Profit",
                color_continuous_scale=[
                    CRIMSON, TERRACOTTA, GOLD
                ]
            )

            fig_profit.update_traces(
                texttemplate="₹%{text:,.0f}",
                textposition="outside",
                textfont=dict(size=13, color=WHITE),
                marker_line=dict(color=WHITE, width=1.1)
            )

            fig_profit.update_yaxes(rangemode="tozero")
            style_chart(fig_profit, 370)

            st.plotly_chart(fig_profit, width="stretch")


# =====================================================
# 16. SALES ANALYTICS
# =====================================================

elif page == "Sales Analytics":

    st.markdown("## 📊 SALES ANALYTICS")

    if filtered_sales.empty:
        st.warning("No sales data available.")

    else:

        choice = st.selectbox(
            "Choose analysis",
            [
                "Daily Revenue",
                "Monthly Revenue",
                "Category Revenue",
                "Payment Revenue",
                "Gross Profit Trend"
            ]
        )

        if choice == "Daily Revenue":

            fig = px.line(
                daily_sales,
                x="Date",
                y="Revenue",
                markers=True,
                color_discrete_sequence=[GOLD]
            )

        elif choice == "Monthly Revenue":

            fig = px.bar(
                monthly_sales,
                x="Month",
                y="Revenue",
                color="Revenue",
                color_continuous_scale="Sunset"
            )

        elif choice == "Category Revenue":

            fig = px.bar(
                category_sales,
                x="Category",
                y="Revenue",
                color="Category",
                color_discrete_sequence=CHART_COLORS
            )

        elif choice == "Payment Revenue":

            fig = px.bar(
                payment_analysis,
                x="Payment_Method",
                y="Revenue",
                color="Payment_Method",
                color_discrete_sequence=CHART_COLORS
            )

        else:

            profit_data = filtered_sales.groupby(
                filtered_sales["Date"].dt.to_period("M")
            )["Gross_Profit"].sum().reset_index()

            profit_data["Month"] = profit_data["Date"].astype(str)

            fig = px.line(
                profit_data,
                x="Month",
                y="Gross_Profit",
                markers=True,
                color_discrete_sequence=[TERRACOTTA]
            )

        style_chart(fig, 430)
        st.plotly_chart(fig, width="stretch")

        st.markdown("### SALES TRANSACTION DETAILS")

        st.dataframe(
            filtered_sales,
            width="stretch",
            hide_index=True
        )


# =====================================================
# 17. PRODUCT ANALYSIS
# =====================================================

elif page == "Product Analysis":

    st.markdown("## 🛍️ PRODUCT PERFORMANCE")

    if filtered_sales.empty:
        st.warning("No product data available.")

    else:

        metric = st.selectbox(
            "Select product metric",
            ["Revenue", "Gross_Profit", "Units_Sold", "Profit_Margin"]
        )

        fig = px.bar(
            product_analysis.sort_values(metric, ascending=False),
            x="Product",
            y=metric,
            color=metric,
            text=metric,
            color_continuous_scale="Sunset"
        )

        fig.update_traces(
            textposition="outside",
            textfont=dict(size=14, color=WHITE)
        )

        style_chart(fig, 430)
        st.plotly_chart(fig, width="stretch")

        st.markdown("### PRODUCT PERFORMANCE TABLE")

        st.dataframe(
            product_analysis,
            width="stretch",
            hide_index=True
        )


# =====================================================
# 18. INVENTORY MANAGEMENT
# =====================================================

elif page == "Inventory":

    st.markdown("## 📦 INVENTORY MANAGEMENT")

    if filtered_sales.empty:
        st.warning("No inventory data available.")

    else:

        st.info("Enter actual opening stock for each product.")

        quantities = filtered_sales.groupby("Product")["Quantity"].sum()
        records = []

        for product in sorted(sales["Product"].dropna().unique()):

            key = f"stock_{product}"

            if key not in st.session_state:
                st.session_state[key] = 100

            opening = st.number_input(
                f"{product} - Opening Stock",
                min_value=0,
                step=1,
                key=key
            )

            sold = int(quantities.get(product, 0))
            remaining = opening - sold

            records.append({
                "Product": product,
                "Opening_Stock": opening,
                "Units_Sold": sold,
                "Remaining_Stock": remaining,
                "Stock_Status": (
                    "Low Stock" if remaining <= 10 else "Available"
                )
            })

        inventory_df = pd.DataFrame(records)

        low_stock = inventory_df[
            inventory_df["Stock_Status"] == "Low Stock"
        ]

        a, b, c = st.columns(3)

        a.metric(
            "Opening Stock",
            f"{inventory_df['Opening_Stock'].sum():,.0f}"
        )

        b.metric(
            "Remaining Stock",
            f"{inventory_df['Remaining_Stock'].sum():,.0f}"
        )

        c.metric("Low Stock Products", len(low_stock))

        fig = px.bar(
            inventory_df,
            x="Product",
            y="Remaining_Stock",
            color="Stock_Status",
            color_discrete_map={
                "Available": TEAL,
                "Low Stock": TERRACOTTA
            },
            text="Remaining_Stock"
        )

        fig.update_traces(
            textposition="outside",
            textfont=dict(size=13, color=WHITE)
        )

        style_chart(fig, 400)
        st.plotly_chart(fig, width="stretch")

        st.dataframe(
            inventory_df,
            width="stretch",
            hide_index=True
        )

        if not low_stock.empty:

            st.warning("Low stock products detected.")

            st.dataframe(
                low_stock,
                width="stretch",
                hide_index=True
            )


# =====================================================
# 19. BUSINESS INSIGHTS
# =====================================================

elif page == "Business Insights":

    st.markdown("""
    <div class="main-header">
        <h1>💡 BUSINESS INTELLIGENCE</h1>
        <p>SMART RETAIL INTELLIGENCE | PERFORMANCE PATTERNS | ACTION PLAN</p>
    </div>
    """, unsafe_allow_html=True)

    if filtered_sales.empty:

        st.warning("No data available.")

    else:

        best_category = category_sales.iloc[0]
        best_product = product_analysis.iloc[0]

        slow_product = product_analysis.sort_values(
            "Units_Sold"
        ).iloc[0]

        best_month = monthly_sales.loc[
            monthly_sales["Revenue"].idxmax()
        ]

        st.markdown(
            '<div class="sidebar-section">01 / BUSINESS HIGHLIGHTS</div>',
            unsafe_allow_html=True
        )

        left, right = st.columns(2, gap="large")

        with left:

            show_insight(
                "HIGHEST REVENUE CATEGORY",
                best_category["Category"],
                "🏆"
            )

            show_insight(
                "MOST PROFITABLE PRODUCT",
                best_product["Product"],
                "⭐"
            )

        with right:

            show_insight(
                "LOWEST SELLING PRODUCT",
                slow_product["Product"],
                "📉"
            )

            show_insight(
                "BEST REVENUE MONTH",
                best_month["Month"],
                "📅"
            )

        st.divider()

        st.markdown(
            '<div class="sidebar-section">02 / FINANCIAL PERFORMANCE</div>',
            unsafe_allow_html=True
        )

        a, b, c = st.columns(3)

        with a:
            show_insight("TOTAL REVENUE", money(total_revenue), "💰")

        with b:
            show_insight("GROSS PROFIT", money(total_gross_profit), "📈")

        with c:
            show_insight("NET PROFIT", money(net_profit), "🏆")

        st.divider()

        st.markdown("## 🚀 BUSINESS IMPROVEMENT RECOMMENDATIONS")

        for i, recommendation in enumerate(recommendations, start=1):
            show_recommendation(i, recommendation)

        st.markdown("""
        <div class="insight-card">
            <div class="insight-label">ABOUT THESE INSIGHTS</div>
            <div class="insight-value" style="font-size:14px;">
                These insights are generated automatically using Python
                business rules based on selected sales data. They are
                not generated by a generative AI model.
            </div>
        </div>
        """, unsafe_allow_html=True)


# =====================================================
# 20. DOWNLOAD REPORTS
# =====================================================

elif page == "Download Reports":

    st.markdown("## 📁 BUSINESS REPORT CENTER")

    if filtered_sales.empty:

        st.warning("No data available for report generation.")

    else:

        summary_data = pd.DataFrame({
            "Metric": [
                "Revenue",
                "Gross Profit",
                "Expenses",
                "Net Profit",
                "Transactions",
                "Units Sold",
                "Profit Margin"
            ],
            "Value": [
                total_revenue,
                total_gross_profit,
                filtered_expenses,
                net_profit,
                total_transactions,
                total_quantity,
                profit_margin
            ]
        })

        recommendations_data = pd.DataFrame({
            "Recommendations": recommendations
        })

        excel_buffer = create_excel_report(
            filtered_sales,
            summary_data,
            category_sales,
            product_analysis,
            inventory_df,
            recommendations_data
        )

        pdf_buffer = create_pdf_report(
            start_date,
            end_date,
            total_revenue,
            total_gross_profit,
            filtered_expenses,
            net_profit,
            total_transactions,
            total_quantity,
            profit_margin,
            recommendations
        )

        csv_data = filtered_sales.to_csv(
            index=False
        ).encode("utf-8")

        a, b, c = st.columns(3)

        with a:

            st.markdown("### 📗 EXCEL")

            st.download_button(
                "Download Excel",
                data=excel_buffer,
                file_name="business_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch"
            )

        with b:

            st.markdown("### 📕 PDF")

            st.download_button(
                "Download PDF",
                data=pdf_buffer,
                file_name="business_report.pdf",
                mime="application/pdf",
                width="stretch"
            )

        with c:

            st.markdown("### 📄 CSV")

            st.download_button(
                "Download CSV",
                data=csv_data,
                file_name="cleaned_sales.csv",
                mime="text/csv",
                width="stretch"
            )


# =====================================================
# 21. DATA QUALITY
# =====================================================

elif page == "Data Quality":

    st.markdown("## 🛡️ DATA QUALITY CENTER")

    a, b, c, d = st.columns(4)

    a.metric("Original Records", original_records)
    b.metric("Cleaned Records", cleaned_records)
    c.metric("Removed Records", removed_records)
    d.metric("Duplicate Rows", duplicate_records)

    a, b, c = st.columns(3)

    a.metric("Missing Values", missing_values)
    b.metric("Invalid Dates", invalid_dates)
    c.metric("Invalid Numeric Rows", invalid_numeric)

    quality_data = pd.DataFrame({
        "Quality Check": [
            "Original Records",
            "Missing Values",
            "Duplicate Rows",
            "Invalid Dates",
            "Invalid Numeric Rows",
            "Negative Value Rows",
            "Zero Quantity Rows",
            "Removed Records",
            "Cleaned Records"
        ],
        "Count": [
            original_records,
            missing_values,
            duplicate_records,
            invalid_dates,
            invalid_numeric,
            negative_records,
            zero_quantity,
            removed_records,
            cleaned_records
        ]
    })

    st.markdown("### DATA QUALITY SUMMARY")

    st.dataframe(
        quality_data,
        width="stretch",
        hide_index=True
    )

    st.markdown("### CLEANED SALES DATASET")

    st.dataframe(
        sales,
        width="stretch",
        hide_index=True
    )

    cleaned_csv = sales.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Cleaned CSV",
        data=cleaned_csv,
        file_name="cleaned_sales_data.csv",
        mime="text/csv"
    )


# =====================================================
# 22. FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    <h3>AI BUSINESS PROFIT ANALYZER</h3>
    <p>SMART RETAIL INTELLIGENCE</p>
    <p style="color:#FFFFFF;font-size:12px;font-weight:600;">
        Sales Analytics • Profit Analysis • Inventory Intelligence
    </p>
</div>
""", unsafe_allow_html=True)
