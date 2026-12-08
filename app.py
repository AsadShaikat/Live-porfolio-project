import os
import re
from datetime import datetime
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------
# 1. PAGE CONFIG & PROFESSIONAL EXECUTIVE THEME (TIMES NEW ROMAN)
# ---------------------------------------------------------
st.set_page_config(
    page_title="HyperGrid — Global Data Center & Power Analytics",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

FONT_STACK = '"Times New Roman", Times, Georgia, serif'

# Cohesive Slate Navy + Steel Blue + Cyan Accent palette
BG_MAIN = "#0b1120"
BG_SIDEBAR = "#0f172a"
BG_CARD = "#1e293b"
BORDER_SUBTLE = "#334155"
TEXT_PRIMARY = "#f1f5f9"
TEXT_MUTED = "#94a3b8"
ACCENT_BLUE = "#2563eb"
ACCENT_BLUE_HOVER = "#1d4ed8"
ACCENT_CYAN = "#38bdf8"
ACCENT_GOLD = "#f59e0b"

st.markdown(
    f"""
    <style>
    html, body, .stApp,
    h1, h2, h3, h4, h5, h6,
    p, label, input, textarea, select, button,
    .stMarkdown, .stText, .stCaption,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] {{
        font-family: {FONT_STACK} !important;
    }}

    .stApp {{
        background-color: {BG_MAIN};
        color: {TEXT_PRIMARY};
    }}

    [data-testid="stSidebar"] {{
        background-color: {BG_SIDEBAR};
        border-right: 1px solid {BORDER_SUBTLE};
    }}

    .block-container {{
        padding-top: 1.3rem;
        padding-bottom: 2.5rem;
    }}

    div[data-testid="stMetric"] {{
        background-color: {BG_CARD};
        border: 1px solid {BORDER_SUBTLE};
        border-top: 3px solid {ACCENT_CYAN};
        padding: 14px 16px;
        border-radius: 10px;
    }}
    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
        color: {TEXT_PRIMARY} !important;
    }}

    div.stButton > button,
    div.stDownloadButton > button {{
        background-color: {ACCENT_BLUE};
        color: #ffffff !important;
        border: 1px solid #3b82f6;
        border-radius: 8px;
        font-family: {FONT_STACK} !important;
        font-weight: 700;
        letter-spacing: 0.3px;
        padding: 0.45rem 0.9rem;
    }}
    div.stButton > button:hover,
    div.stDownloadButton > button:hover {{
        background-color: {ACCENT_BLUE_HOVER};
        border-color: {ACCENT_CYAN};
        color: #ffffff !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 2. DATA LOADING & SAFE SCHEMA NORMALIZATION
# ---------------------------------------------------------
def _read_csv_safe(source):
    for enc in ("utf-8", "latin1"):
        try:
            if hasattr(source, "seek"):
                source.seek(0)
            return pd.read_csv(source, encoding=enc)
        except UnicodeDecodeError:
            continue
    if hasattr(source, "seek"):
        source.seek(0)
    return pd.read_csv(source, errors="replace")


def _find_col(columns, keywords, exclude_keywords=None):
    exclude_keywords = exclude_keywords or []
    for kw in keywords:
        pattern = re.compile(rf"(?<![a-z0-9]){re.escape(kw.lower())}(?![a-z0-9])")
        for col in columns:
            low = col.lower()
            if any(ex in low for ex in exclude_keywords):
                continue
            if pattern.search(low) or kw.lower() in low:
                return col
    return None


def _parse_numeric(series):
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    cleaned = (
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.extract(r"([-+]?\d*\.?\d+)", expand=False)
    )
    return pd.to_numeric(cleaned, errors="coerce")


def _generate_fallback_data():
    rng = np.random.default_rng(42)
    countries = [
        ("United States", "North America", "Ashburn", 420, 48.0),
        ("United Kingdom", "Europe", "London", 95, 24.0),
        ("Germany", "Europe", "Frankfurt", 88, 28.0),
        ("China", "Asia", "Beijing", 140, 42.0),
        ("Japan", "Asia", "Tokyo", 72, 22.0),
        ("Singapore", "Asia", "Singapore", 45, 34.0),
        ("India", "Asia", "Mumbai", 68, 26.0),
        ("France", "Europe", "Paris", 62, 20.0),
        ("Netherlands", "Europe", "Amsterdam", 58, 25.0),
        ("Canada", "North America", "Toronto", 64, 21.0),
        ("Australia", "Oceania", "Sydney", 54, 19.0),
        ("Brazil", "South America", "Sao Paulo", 46, 18.0),
        ("Ireland", "Europe", "Dublin", 38, 36.0),
        ("United Arab Emirates", "Middle East", "Dubai", 32, 27.0),
        ("South Korea", "Asia", "Seoul", 41, 25.0),
        ("Sweden", "Europe", "Stockholm", 29, 30.0),
    ]
    operators = [
        "Equinix", "Digital Realty", "AWS", "Microsoft Azure",
        "Google Cloud", "NTT Global Data Centers", "CyrusOne",
        "QTS Realty", "KDDI Telehouse", "GDS Holdings",
    ]
    tiers = ["Tier III", "Tier IV", "Tier II", "Hyperscale"]
    rows = []
    idx = 1
    for country, region, city, count, avg_mw in countries:
        for _ in range(count):
            op = rng.choice(operators)
            tier = rng.choice(tiers, p=[0.48, 0.22, 0.12, 0.18])
            mult = 1.65 if tier == "Hyperscale" else (1.2 if tier == "Tier IV" else 0.85)
            mw = round(max(1.5, rng.lognormal(np.log(avg_mw * mult), 0.55)), 1)
            sqft = int(mw * rng.integers(5500, 9500))
            rows.append({
                "Facility Name": f"{op} {country[:3].upper()}-{idx:04d}",
                "Country": country,
                "City": city,
                "Region": region,
                "Operator": op,
                "Facility Type": tier,
                "Power Capacity (MW)": mw,
                "Floor Area (Sq Ft)": sqft,
            })
            idx += 1
    return pd.DataFrame(rows)


COUNTRY_TO_REGION = {
    "united states": "North America", "usa": "North America", "canada": "North America", "mexico": "North America",
    "united kingdom": "Europe", "uk": "Europe", "germany": "Europe", "france": "Europe", "netherlands": "Europe",
    "ireland": "Europe", "sweden": "Europe", "spain": "Europe", "italy": "Europe", "switzerland": "Europe",
    "poland": "Europe", "norway": "Europe", "finland": "Europe", "denmark": "Europe", "belgium": "Europe",
    "china": "Asia", "japan": "Asia", "singapore": "Asia", "india": "Asia", "south korea": "Asia",
    "hong kong": "Asia", "indonesia": "Asia", "malaysia": "Asia", "thailand": "Asia", "taiwan": "Asia",
    "australia": "Oceania", "new zealand": "Oceania",
    "brazil": "South America", "chile": "South America", "colombia": "South America", "argentina": "South America",
    "united arab emirates": "Middle East", "uae": "Middle East", "saudi arabia": "Middle East", "qatar": "Middle East",
    "south africa": "Africa", "nigeria": "Africa", "kenya": "Africa", "egypt": "Africa",
}


def normalize_dataframe(raw_df):
    df = raw_df.copy()
    cols = list(df.columns)

    c_name = _find_col(cols, ["facility name", "name", "facility", "title", "center"], ["power", "mw", "area"])
    c_country = _find_col(cols, ["country", "nation"], ["power", "mw", "area"])
    c_city = _find_col(cols, ["city", "metro", "town"], ["power", "mw", "capacity", "area", "country", "region"])
    c_region = _find_col(cols, ["region", "continent"], ["power", "mw", "area"])
    c_operator = _find_col(cols, ["operator", "provider", "company", "owner", "brand"], ["power", "mw", "area"])
    c_tier = _find_col(cols, ["facility type", "tier", "type", "category", "class"], ["power", "mw", "area"])
    c_power = _find_col(cols, ["power capacity (mw)", "power", "mw", "megawatt", "capacity", "load"], ["area", "sqft"])
    c_area = _find_col(cols, ["floor area (sq ft)", "area", "sqft", "sq_ft", "size", "space"], ["power", "mw"])

    audit = {
        "raw_rows": len(raw_df),
        "raw_cols": len(raw_df.columns),
        "mapped_columns": {
            "Facility Name": c_name or "Generated ID",
            "Country": c_country or "Defaulted",
            "City": c_city or "Not Specified",
            "Region": c_region or "Derived from Country",
            "Operator": c_operator or "Defaulted",
            "Facility Type": c_tier or "Defaulted",
            "Power Capacity (MW)": c_power or "Estimated",
            "Floor Area (Sq Ft)": c_area or "Estimated from MW",
        },
        "imputed_power_count": 0,
    }

    out = pd.DataFrame()
    out["Facility Name"] = df[c_name].fillna("Unnamed Facility").astype(str) if c_name else [f"DC-{i+1}" for i in range(len(df))]
    out["Country"] = df[c_country].fillna("Unknown").astype(str).str.strip() if c_country else "Unknown"
    out["City"] = df[c_city].fillna("Not Specified").astype(str).str.strip() if c_city else "Not Specified"
    out["Operator"] = df[c_operator].fillna("Independent / Other").astype(str).str.strip() if c_operator else "Independent / Other"
    out["Facility Type"] = df[c_tier].fillna("Standard Colocation").astype(str).str.strip() if c_tier else "Standard Colocation"

    if c_region:
        out["Region"] = df[c_region].fillna("Other").astype(str).str.strip()
    else:
        out["Region"] = out["Country"].str.lower().map(COUNTRY_TO_REGION).fillna("Other / Global")

    if c_power:
        parsed_mw = _parse_numeric(df[c_power])
        audit["imputed_power_count"] = int(parsed_mw.isna().sum())
        median_mw = parsed_mw.median() if pd.notna(parsed_mw.median()) and parsed_mw.median() > 0 else 18.0
        out["Power Capacity (MW)"] = parsed_mw.fillna(round(float(median_mw), 1))
    else:
        rng = np.random.default_rng(101)
        audit["imputed_power_count"] = len(out)
        out["Power Capacity (MW)"] = np.round(rng.uniform(5.0, 45.0, size=len(out)), 1)

    if c_area:
        parsed_area = _parse_numeric(df[c_area])
        out["Floor Area (Sq Ft)"] = parsed_area.fillna((out["Power Capacity (MW)"] * 7200).round(0))
    else:
        out["Floor Area (Sq Ft)"] = (out["Power Capacity (MW)"] * 7200).round(0)

    out["Power Density (W/Sq Ft)"] = np.where(
        out["Floor Area (Sq Ft)"] > 0,
        (out["Power Capacity (MW)"] * 1_000_000) / out["Floor Area (Sq Ft)"],
        0,
    ).round(1)

    out["Scale Segment"] = pd.cut(
        out["Power Capacity (MW)"],
        bins=[0, 10, 30, 75, float("inf")],
        labels=["Edge / Small (<10 MW)", "Enterprise (10-30 MW)", "Large Colocation (30-75 MW)", "Hyperscale (>75 MW)"],
    ).astype(str)

    return out, audit


@st.cache_data
def load_dataset(uploaded_file=None):
    if uploaded_file is not None:
        raw = _read_csv_safe(uploaded_file)
        norm_df, audit = normalize_dataframe(raw)
        return norm_df, audit, f"Uploaded CSV ({uploaded_file.name})"

    for path in ["data/world_data_centers.csv", "world_data_centers.csv", "data/data_centers.csv"]:
        if os.path.exists(path):
            raw = _read_csv_safe(path)
            norm_df, audit = normalize_dataframe(raw)
            return norm_df, audit, f"Local File ({path})"

    norm_df, audit = normalize_dataframe(_generate_fallback_data())
    return norm_df, audit, "Built-in Sample Dataset"


# ---------------------------------------------------------
# 3. SIDEBAR: UPLOAD, BUTTONS, "NAVIGATE DASHBOARD" TOP OF REGION, THEN FILTERS
# ---------------------------------------------------------
with st.sidebar:
    st.title("🌐 HyperGrid Control")
    st.caption("Filters apply to the relevant charts and tables.")

    uploaded_csv = st.file_uploader("Upload Kaggle CSV (Optional)", type=["csv"])

    sb_c1, sb_c2 = st.columns(2)
    with sb_c1:
        if st.button("🔄 Refresh", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    with sb_c2:
        reset_filters = st.button("↺ Reset", use_container_width=True)

df, audit_info, data_source_label = load_dataset(uploaded_csv)

if reset_filters:
    for k in ["f_reg", "f_country", "f_op", "f_seg", "f_mw"]:
        if k in st.session_state:
            del st.session_state[k]
    st.rerun()

with st.sidebar:
    st.divider()

    st.subheader("Navigate dashboard")
    page = st.radio(
        "Navigate dashboard",
        options=[
            "Dashboard",
            "1. Global Footprint",
            "2. Operator Scaling",
            "3. Charts & Trends",
            "4. Expansion Simulator",
            "5. Data Explorer & Audit",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.subheader("Filters")

    all_regions = sorted(df["Region"].unique().tolist())
    selected_regions = st.multiselect("Region", all_regions, default=all_regions, key="f_reg")

    avail_countries = sorted(df[df["Region"].isin(selected_regions)]["Country"].unique().tolist())
    selected_countries = st.multiselect("Country (Empty = All)", avail_countries, default=[], key="f_country")

    top_ops = df["Operator"].value_counts().head(15).index.tolist()
    selected_ops = st.multiselect("Operator (Empty = All)", top_ops, default=[], key="f_op")

    all_segments = sorted(df["Scale Segment"].unique().tolist())
    selected_segments = st.multiselect("Scale Segment", all_segments, default=all_segments, key="f_seg")

    min_mw, max_mw = float(df["Power Capacity (MW)"].min()), float(df["Power Capacity (MW)"].max())
    if min_mw < max_mw:
        mw_range = st.slider("Power Capacity (MW)", min_value=min_mw, max_value=max_mw, value=(min_mw, max_mw), key="f_mw")
    else:
        mw_range = (min_mw, max_mw)

# Apply Filters
filtered = df[
    (df["Region"].isin(selected_regions))
    & (df["Scale Segment"].isin(selected_segments))
    & (df["Power Capacity (MW)"] >= mw_range[0])
    & (df["Power Capacity (MW)"] <= mw_range[1])
]
if selected_countries:
    filtered = filtered[filtered["Country"].isin(selected_countries)]
if selected_ops:
    filtered = filtered[filtered["Operator"].isin(selected_ops)]

# ---------------------------------------------------------
# 4. HEADER & SHARED AGGREGATIONS
# ---------------------------------------------------------
st.title("🌐 HyperGrid: Global Data Center & Power Analytics")
st.markdown("An interactive analysis of global data center capacity, regional distribution, operator scaling, and grid expansion.")


if uploaded_csv is not None:
    st.success(f"Loaded custom dataset **{uploaded_csv.name}** ({len(df):,} records).")

if filtered.empty:
    st.warning("No facilities match your current filter selection. Click **Reset** in the sidebar.")
    st.stop()

total_facilities = len(filtered)
total_mw = filtered["Power Capacity (MW)"].sum()
avg_mw = filtered["Power Capacity (MW)"].mean()
avg_density = filtered["Power Density (W/Sq Ft)"].mean()

country_mw_series = filtered.groupby("Country")["Power Capacity (MW)"].sum()
top_country = country_mw_series.idxmax()
top_country_share = (country_mw_series.max() / total_mw * 100) if total_mw > 0 else 0
hhi_index = int(((country_mw_series / total_mw) * 100).pow(2).sum()) if total_mw > 0 else 0
market_regime = "High Concentration" if hhi_index > 2500 else ("Moderate" if hhi_index > 1500 else "Competitive")

country_agg = (
    filtered.groupby(["Country", "Region"], as_index=False)
    .agg(
        Facilities=("Facility Name", "count"),
        Total_MW=("Power Capacity (MW)", "sum"),
        Avg_MW=("Power Capacity (MW)", "mean"),
    )
    .sort_values("Total_MW", ascending=False)
)

region_agg = (
    filtered.groupby("Region", as_index=False)
    .agg(
        Facilities=("Facility Name", "count"),
        Total_MW=("Power Capacity (MW)", "sum"),
        Avg_MW=("Power Capacity (MW)", "mean"),
    )
    .sort_values("Total_MW", ascending=False)
)

op_agg = (
    filtered.groupby("Operator", as_index=False)
    .agg(
        Facilities=("Facility Name", "count"),
        Total_MW=("Power Capacity (MW)", "sum"),
        Avg_MW=("Power Capacity (MW)", "mean"),
    )
    .sort_values("Total_MW", ascending=False)
)
lead_op = op_agg.iloc[0]

PLOTLY_FONT = dict(family=FONT_STACK, size=13, color=TEXT_PRIMARY)


def style_plotly(fig, height=400, showlegend=True):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG_MAIN,
        plot_bgcolor=BG_SIDEBAR,
        height=height,
        margin=dict(l=0, r=10, t=42, b=0),
        showlegend=showlegend,
        font=PLOTLY_FONT,
    )
    return fig


# ---------------------------------------------------------
# 5. PAGE ROUTING
# ---------------------------------------------------------
if page == "Dashboard":
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Facilities", f"{total_facilities:,}", f"{filtered['Country'].nunique()} Countries")
    k2.metric("Total Power Capacity", f"{total_mw:,.1f} MW", f"{total_mw / 1000:.2f} GW Total")
    k3.metric("Avg Capacity / Facility", f"{avg_mw:.1f} MW", f"Median: {filtered['Power Capacity (MW)'].median():.1f} MW")
    k4.metric("Top Market", top_country, f"{top_country_share:.1f}% of MW")

    x1, x2, x3 = st.columns(3)
    x1.metric("Avg Power Density", f"{avg_density:.1f} W/Sq Ft", "Rack Intensity")
    x2.metric("Geographic HHI Index", f"{hhi_index:,}", market_regime)
    x3.metric("Hyperscale (>75 MW)", f"{(filtered['Power Capacity (MW)'] > 75).sum():,}", "High-Load Sites")

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Capacity by Region (MW)")
        st.bar_chart(region_agg.set_index("Region")["Total_MW"], height=340)
    with c2:
        st.subheader("Top 10 Countries (MW)")
        st.bar_chart(country_agg.head(10).set_index("Country")["Total_MW"], height=340)

    st.subheader("Ranked Facility Capacity Trend (Top 50 Sites)")
    top50_mw = filtered.sort_values("Power Capacity (MW)", ascending=False).head(50).reset_index(drop=True)
    top50_mw["Rank"] = top50_mw.index + 1
    st.line_chart(top50_mw.set_index("Rank")["Power Capacity (MW)"], height=300)

elif page == "1. Global Footprint":
    st.subheader("Global Footprint")
    st.markdown("> *Business Question 1: Which countries and regions hold the highest concentration of data center capacity, and where are the biggest regional infrastructure gaps?*")

    top3_countries = country_agg.head(3)["Country"].tolist()
    top3_share = country_agg.head(3)["Total_MW"].sum() / total_mw * 100
    lowest_region = region_agg.iloc[-1]["Region"]
    st.info(
        f"**Answer :** Top 3 markets (**{', '.join(top3_countries)}**) hold **{top3_share:.1f}%** of capacity "
        f"({country_agg.head(3)['Total_MW'].sum():,.1f} MW), while **{lowest_region}** has the lowest regional capacity."
    )

    col_map, col_bar = st.columns([1.3, 1])
    with col_map:
        fig_map = px.choropleth(
            country_agg,
            locations="Country",
            locationmode="country names",
            color="Total_MW",
            hover_name="Country",
            hover_data={"Facilities": True, "Total_MW": ":.1f", "Avg_MW": ":.1f"},
            color_continuous_scale="Blues",
            title="World Map: Power Capacity by Country (MW)",
        )
        style_plotly(fig_map, height=420)
        st.plotly_chart(fig_map, use_container_width=True)

    with col_bar:
        st.markdown("#### Top 12 Countries (MW)")
        st.bar_chart(country_agg.head(12).set_index("Country")["Total_MW"], height=420)

    fig_tree = px.treemap(
        filtered,
        path=["Region", "Country", "Facility Type"],
        values="Power Capacity (MW)",
        color="Power Capacity (MW)",
        color_continuous_scale="Tealgrn",
        title="Breakdown: Region -> Country -> Facility Type",
    )
    style_plotly(fig_tree, height=410)
    st.plotly_chart(fig_tree, use_container_width=True)

elif page == "2. Operator Scaling":
    st.subheader("Operator Scaling")
    st.markdown("> *Business Question 2: How does facility power capacity (MW) scale across major operators and facility tiers, and is capacity driven by more sites or larger hyperscale builds?*")

    multi_ops = op_agg[op_agg["Facilities"] >= 2].sort_values("Avg_MW", ascending=False)
    hyperscale_label = (
        f"{multi_ops.iloc[0]['Operator']} ({multi_ops.iloc[0]['Avg_MW']:.1f} MW/site)"
        if not multi_ops.empty
        else f"{lead_op['Operator']} ({lead_op['Avg_MW']:.1f} MW/site)"
    )

    st.success(
        f"**Answer :** **{lead_op['Operator']}** leads total capacity with **{lead_op['Total_MW']:,.1f} MW** across "
        f"**{int(lead_op['Facilities'])}** facilities, while **{hyperscale_label}** has the highest average MW per site."
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Top 10 Operators (Total MW)")
        st.bar_chart(op_agg.head(10).set_index("Operator")["Total_MW"], height=400)

    with c2:
        tier_mw = filtered.groupby("Facility Type")["Power Capacity (MW)"].sum().sort_values(ascending=False)
        st.markdown("#### Total MW by Facility Tier")
        st.bar_chart(tier_mw, height=400)

    fig_scatter = px.scatter(
        op_agg,
        x="Facilities",
        y="Avg_MW",
        size="Total_MW",
        color="Operator",
        hover_name="Operator",
        title="Operator Matrix: Site Count vs. Average MW per Site",
        labels={"Facilities": "Number of Facilities", "Avg_MW": "Avg Power per Facility (MW)"},
    )
    fig_scatter.add_vline(x=float(op_agg["Facilities"].median()), line_dash="dash", line_color=TEXT_MUTED, annotation_text="Median Sites")
    fig_scatter.add_hline(y=float(op_agg["Avg_MW"].median()), line_dash="dash", line_color=TEXT_MUTED, annotation_text="Median MW/Site")
    style_plotly(fig_scatter, height=420, showlegend=False)
    st.plotly_chart(fig_scatter, use_container_width=True)

elif page == "3. Charts & Trends":
    st.subheader("Charts, Pie Breakdown & Trends")
    st.markdown("Easy-to-read charts combining basic bar/line/pie visuals with Pareto and power-density summaries.")

    s1, s2 = st.columns(2)
    with s1:
        seg_counts = filtered["Scale Segment"].value_counts().reset_index()
        seg_counts.columns = ["Scale Segment", "Facilities"]
        fig_pie = px.pie(
            seg_counts,
            names="Scale Segment",
            values="Facilities",
            hole=0.35,
            title="Donut Chart: Share of Facilities by Scale Segment",
        )
        style_plotly(fig_pie, height=390)
        st.plotly_chart(fig_pie, use_container_width=True)

    with s2:
        st.markdown("#### Facility Count by Region")
        st.bar_chart(region_agg.set_index("Region")["Facilities"], height=350)

    p1, p2 = st.columns(2)
    with p1:
        pareto_df = country_agg.copy()
        pareto_df["Cumulative %"] = (pareto_df["Total_MW"].cumsum() / pareto_df["Total_MW"].sum()) * 100
        pareto_top = pareto_df.head(12)

        fig_pareto = go.Figure()
        fig_pareto.add_trace(go.Bar(x=pareto_top["Country"], y=pareto_top["Total_MW"], name="Capacity (MW)", marker_color=ACCENT_CYAN))
        fig_pareto.add_trace(
            go.Scatter(
                x=pareto_top["Country"],
                y=pareto_top["Cumulative %"],
                name="Cumulative %",
                yaxis="y2",
                mode="lines+markers",
                line=dict(color=ACCENT_GOLD, width=3),
            )
        )
        style_plotly(fig_pareto, height=400)
        fig_pareto.update_layout(
            title="Top 12 Countries & Cumulative Share",
            yaxis=dict(title="Power Capacity (MW)"),
            yaxis2=dict(title="Cumulative Share (%)", overlaying="y", side="right", range=[0, 105]),
        )
        st.plotly_chart(fig_pareto, use_container_width=True)

    with p2:
        fig_hist = px.histogram(
            filtered,
            x="Power Density (W/Sq Ft)",
            color="Scale Segment",
            nbins=25,
            title="Power Density Distribution (W/Sq Ft)",
        )
        style_plotly(fig_hist, height=400)
        st.plotly_chart(fig_hist, use_container_width=True)

elif page == "4. Expansion Simulator":
    st.subheader("Regional Grid & Capacity Expansion Simulator")
    st.write("Model the grid power, build CapEx, and estimated emissions of adding new data center facilities.")

    sim_c1, sim_c2, sim_c3 = st.columns(3)
    with sim_c1:
        target_region = st.selectbox("Target Expansion Region", sorted(df["Region"].unique()))
    with sim_c2:
        new_sites = st.slider("New Facilities to Deploy", min_value=1, max_value=25, value=5)
    with sim_c3:
        mw_per_site = st.slider("Target Power per Facility (MW)", min_value=10, max_value=150, value=45, step=5)

    pue_ratio = st.slider("Target Power Usage Effectiveness (PUE)", min_value=1.10, max_value=1.80, value=1.25, step=0.05)

    existing_reg_mw = df[df["Region"] == target_region]["Power Capacity (MW)"].sum()
    added_it_mw = new_sites * mw_per_site
    total_grid_draw_mw = added_it_mw * pue_ratio
    est_capex_b = (added_it_mw * 9.5) / 1000
    annual_co2_kt = total_grid_draw_mw * 8760 * 0.385 / 1000
    growth_pct = (added_it_mw / existing_reg_mw * 100) if existing_reg_mw > 0 else 100.0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Added IT Capacity", f"+{added_it_mw:,.0f} MW", f"+{growth_pct:.1f}% vs Existing")
    m2.metric("Total Grid Load (with PUE)", f"{total_grid_draw_mw:,.1f} MW", f"PUE {pue_ratio:.2f}")
    m3.metric("Estimated Build CapEx", f"${est_capex_b:.2f}B", "@ $9.5M / MW")
    m4.metric("New Regional Total", f"{existing_reg_mw + added_it_mw:,.0f} MW", f"~{annual_co2_kt:,.0f} kt CO2/yr")

    scenarios_df = pd.DataFrame([
        {"Scenario": "Conservative Edge", "Added IT MW": 3 * 20, "Total Grid MW": 3 * 20 * 1.35},
        {"Scenario": "Custom Plan", "Added IT MW": added_it_mw, "Total Grid MW": total_grid_draw_mw},
        {"Scenario": "AI Hyperscale Surge", "Added IT MW": 12 * 100, "Total Grid MW": 12 * 100 * 1.18},
    ])
    st.markdown("#### Scenario Comparison (MW)")
    st.bar_chart(scenarios_df.set_index("Scenario")[["Added IT MW", "Total Grid MW"]], height=340)

elif page == "5. Data Explorer & Audit":
    st.subheader("Data Explorer & Schema Audit")
    st.markdown("Explore summary tables and sample-level records from the filtered dataset.")

    table_choice = st.selectbox(
        "Choose a table",
        options=[
            "Country summary",
            "Region summary",
            "Operator summary",
            "Facility records (filtered)",
        ],
    )

    search_term = st.text_input(
        "Search by Facility Name, Country, City, or Operator",
        placeholder="e.g., Equinix, Singapore, Tier IV...",
    )

    facility_df = filtered.copy()
    if search_term.strip():
        mask = (
            facility_df["Facility Name"].str.contains(search_term, case=False, na=False)
            | facility_df["Country"].str.contains(search_term, case=False, na=False)
            | facility_df["City"].str.contains(search_term, case=False, na=False)
            | facility_df["Operator"].str.contains(search_term, case=False, na=False)
        )
        facility_df = facility_df[mask]

    if table_choice == "Country summary":
        active_table = country_agg.round(2)
    elif table_choice == "Region summary":
        active_table = region_agg.round(2)
    elif table_choice == "Operator summary":
        active_table = op_agg.round(2)
    else:
        active_table = facility_df

    st.caption(f"{len(active_table):,} rows x {len(active_table.columns)} columns")
    st.dataframe(active_table, use_container_width=True, height=380)

    exp_c1, exp_c2 = st.columns(2)
    with exp_c1:
        st.download_button(
            label="⬇️ Download Selected Table (.CSV)",
            data=active_table.to_csv(index=False).encode("utf-8"),
            file_name="HyperGrid_selected_table.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with exp_c2:
        brief_txt = (
            f"HyperGrid EXECUTIVE BRIEFING\n"
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
            f"Source: {data_source_label}\n"
            f"--------------------------------------------------\n"
            f"Facilities Analyzed: {total_facilities:,} across {filtered['Country'].nunique()} countries\n"
            f"Total Power Capacity: {total_mw:,.1f} MW ({total_mw / 1000:.2f} GW)\n"
            f"Average Capacity / Site: {avg_mw:.1f} MW\n"
            f"Average Power Density: {avg_density:.1f} W/Sq Ft\n"
            f"Top Market: {top_country} ({top_country_share:.1f}% share) | HHI: {hhi_index:,} ({market_regime})\n"
            f"Leading Operator: {lead_op['Operator']} ({lead_op['Total_MW']:,.1f} MW across {int(lead_op['Facilities'])} sites)\n"
        ).encode("utf-8")
        st.download_button(
            label="📄 Download Executive Briefing (.TXT)",
            data=brief_txt,
            file_name="HyperGrid_executive_briefing.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.divider()
    st.markdown("### Schema & Data Quality Audit")
    q1, q2, q3 = st.columns(3)
    q1.metric("Raw Source Rows", f"{audit_info['raw_rows']:,}", f"{audit_info['raw_cols']} Columns")
    q2.metric("Imputed Capacity Rows", f"{audit_info['imputed_power_count']:,}", "Median Imputed")
    q3.metric("Filtered Record Share", f"{len(filtered)/len(df)*100:.1f}%", f"{len(filtered):,} / {len(df):,} Rows")


with st.expander("ℹ️ Data Cleaning & Methodology Notes"):
    st.markdown(
        """
        - **Schema Normalization:** Standardizes country names, regional groupings, and power ratings (`MW`) from Kaggle CSV exports.
        - **Missing Value Handling:** Missing numeric power capacity entries are imputed using the dataset median rather than dropping rows.
        - **Power Density Calculation:** Estimated in Watts per Square Foot (`(MW x 1,000,000) / Floor Area`).
        - **Geographic HHI Index:** Sum of squared country market shares (`0-10,000` scale) to measure concentration.
        """
    )
