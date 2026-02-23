import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from PIL import Image

# --- REIFENHÄUSER BRANDING & CUSTOM CSS ---
st.set_page_config(page_title="Reifenhäuser ROI Advisor", layout="wide")

# Custom CSS to inject Futura-like feel and Reifenhäuser colors
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: "Futura Std Medium", "Futura", "Century Gothic", "Geneva", sans-serif;
        color: #002D5A; /* Reifenhäuser Navy */
    }
    
    .stApp {
        background-color: #FFFFFF;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #002D5A !important;
    }
    section[data-testid="stSidebar"] .css-17l244g, section[data-testid="stSidebar"] .stMarkdown p {
        color: white;
    }

    /* Heading Colors */
    h1, h2, h3 {
        color: #002D5A !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* Metric Styling */
    [data-testid="stMetricValue"] {
        color: #00AEEF !important; /* Reifenhäuser Cyan */
        font-weight: bold;
    }

    /* Button Styling */
    .stButton>button {
        background-color: #00AEEF;
        color: white;
        border-radius: 5px;
        border: none;
    }
    </style>
    """, unsafe_allow_html=True)

# --- HEADER SECTION: LOGOS ---
col_logo_1, col_logo_spacer, col_logo_2 = st.columns([1, 2, 1])

with col_logo_1:
    # Official Reifenhäuser Logo from web
    st.image("https://reifenhauser.com/custom/themes/reifenhauser/dist/images/logo-reifenhauser.svg", width=250)

with col_logo_2:
    uploaded_logo = st.file_uploader("Upload Customer Logo", type=["png", "jpg", "jpeg"])
    if uploaded_logo:
        st.image(uploaded_logo, width=150)
    else:
        st.info("Upload customer logo to personalize")

st.title("Strategic ROI & Profitability Calculator")
st.markdown("---")

# --- SIDEBAR & LANGUAGES ---
st.sidebar.title("Navigation")
languages = {
    "English": {"interest": "Interest Rate", "depr": "Depreciation Years", "resin": "Resin Savings", "payback": "Payback Period", "vat": "VAT %"},
    "Deutsch": {"interest": "Zinssatz", "depr": "Abschreibungsjahre", "resin": "Harzersparnis", "payback": "Amortisationszeit", "vat": "MwSt %"},
    "Español": {"interest": "Tasa de Interés", "depr": "Años de Depreciación", "resin": "Ahorro de Resina", "payback": "Periodo de Retorno", "vat": "IVA %"},
    "Français": {"interest": "Taux d'intérêt", "depr": "Années d'amortissement", "resin": "Économie de Résine", "payback": "Délai de Récupération", "vat": "TVA %"},
    "Arabic": {"interest": "سعر الفائدة", "depr": "سنوات الاستهلاك", "resin": "توفير الراتنج", "payback": "فترة الاسترداد", "vat": "ضريبة القيمة المضافة"}
}
lang_choice = st.sidebar.selectbox("Language", list(languages.keys()))
L = languages[lang_choice]

# --- COUNTRY DATA & CURRENCY ---
countries = {
    "Qatar": {"curr": "QAR", "vat": 0, "interest": 4.5, "salary": 4500},
    "Germany": {"curr": "EUR", "vat": 19, "interest": 3.0, "salary": 5500},
    "USA": {"curr": "USD", "vat": 0, "interest": 6.5, "salary": 6000},
    "Other": {"curr": "EUR", "vat": 0, "interest": 5.0, "salary": 3000}
}
selected_country = st.sidebar.selectbox("Target Country", list(countries.keys()))
display_currency = st.sidebar.text_input("Currency Display", value=countries[selected_country]["curr"])

# --- INPUTS ---
col_in1, col_in2, col_in3 = st.columns(3)

with col_in1:
    st.subheader("Financials")
    capex = st.number_input("Investment (€)", value=1500000, step=50000)
    interest = st.slider(L["interest"], 0.0, 15.0, countries[selected_country]["interest"]) / 100
    years = st.number_input(L["depr"], 1, 20, 10)

with col_in2:
    st.subheader("Production")
    output = st.number_input("Output (kg/h)", value=500)
    resin_price = st.number_input("Resin Price (€/kg)", value=1.50)
    uptime = st.slider("Annual Uptime (Hours)", 4000, 8760, 7500)

with col_in3:
    st.subheader("Technology Gap")
    st.write("Precision Advantage")
    comp_tol = st.slider("Competitor Tolerance ±%", 3.0, 8.0, 5.0)
    reif_tol = st.slider("Reifenhäuser Tolerance ±%", 0.5, 3.0, 1.2)

# --- MATH LOGIC ---
# Resin saved via Down-gauging
material_savings_pct = (comp_tol - reif_tol) / 100
annual_resin_saved = output * uptime * material_savings_pct
annual_cash_savings = annual_resin_saved * resin_price

# ROI
payback = capex / annual_cash_savings if annual_cash_savings > 0 else 0

# --- DASHBOARD ---
st.markdown(f"### Results for {selected_country}")
kpi1, kpi2, kpi3 = st.columns(3)
kpi1.metric("Annual Savings", f"{display_currency} {annual_cash_savings:,.0f}")
kpi2.metric("Payback Period", f"{payback:.1f} Years")
kpi3.metric("Material Saved", f"{annual_resin_saved:,.0f} kg/yr")

# --- CHART ---
years_list = list(range(0, years + 1))
cumulative_savings = [(annual_cash_savings * y) - capex for y in years_list]

fig = go.Figure()
fig.add_trace(go.Scatter(x=years_list, y=cumulative_savings, 
                         mode='lines+markers', 
                         line=dict(color='#00AEEF', width=4),
                         marker=dict(color='#002D5A', size=10),
                         name='Cumulative Cash Flow'))

fig.add_hline(y=0, line_dash="dash", line_color="#FF4B4B", annotation_text="Break-even Point")
fig.update_layout(
    title="ROI Timeline (10 Year Projection)",
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family="Futura, sans-serif", size=14, color="#002D5A")
)
st.plotly_chart(fig, use_container_width=True)

st.markdown("""---""")
st.caption("Reifenhäuser Blown Film - Confidential Strategic Tool")
