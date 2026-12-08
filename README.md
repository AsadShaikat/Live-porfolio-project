# 🌐 Global Data Center Infrastructure & Power Capacity Analytics

An interactive Python & Streamlit portfolio dashboard analyzing global data center distribution, power capacity (MW), and operator scaling strategies.

## 📊 Business Questions Answered
1. **Geographic Concentration & Infrastructure Gaps:** Which countries and regions hold the highest concentration of data center capacity, and where are the biggest regional infrastructure gaps?
2. **Power Density & Operator Scaling:** How does facility power capacity (MW) scale across major operators and facility tiers, and is capacity driven by more sites or larger hyperscale builds?

## 🚀 Features
- **Live Sidebar Filtering:** Filter dynamically by Region, Country, Operator, and Power Capacity (MW).
- **6 Interactive Visualizations:** Choropleth World Map, Top Countries Bar Chart, Regional/Tier Treemap, Operator Capacity Bar Chart, Tier Box Plot, and Operator Strategy Bubble Matrix.
- **Capacity Expansion Simulator:** Model regional grid load (PUE-adjusted) and CapEx impact for new data center deployments.
- **Searchable Data Table & CSV Export:** Filter records by keyword and download results directly.

## 🛠️ Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py