import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns

# ===============================
# 1. App Config
# ===============================
st.set_page_config(page_title="COVID-19 EDA Dashboard", layout="wide")
st.title("🦠 COVID-19 Exploratory Data Analysis Dashboard")

# ===============================
# 2. Load Data
# ===============================
@st.cache_data
def load_data():
    df = pd.read_csv("covid_19_clean_complete.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df

df = load_data()

# Latest snapshot
latest_date = df["Date"].max()
latest = df[df["Date"] == latest_date]

df["Province/State"] = df["Province/State"].fillna(df["Country/Region"])

# ===============================
# 3. Sidebar Controls (no date filter)
# ===============================
st.sidebar.header("⚙️ Filters")

# Dropdown: choose country
countries = ["All"] + sorted(df["Country/Region"].unique())
selected_country = st.sidebar.selectbox("Select Country", countries)

# WHO region filter
regions = ["All"] + sorted(df["WHO Region"].dropna().unique())
selected_region = st.sidebar.selectbox("Select WHO Region", regions)

# Apply filters (no date filter here)
filtered = df.copy()
if selected_country != "All":
    filtered = filtered[filtered["Country/Region"] == selected_country]
if selected_region != "All":
    filtered = filtered[filtered["WHO Region"] == selected_region]

# ===============================
# 4. Data Overview
# ===============================
st.subheader("📂 Data Overview")
st.write(filtered.sort_values("Confirmed", ascending=False ).head(30))

# ===============================
# 5. Trends
# ===============================
st.subheader("🌍 Trends")
trend = filtered.groupby("Date")[["Confirmed","Deaths","Recovered","Active"]].sum().reset_index()

fig1 = px.line(trend, x="Date", y=["Confirmed","Deaths","Recovered","Active"],
               title="COVID-19 Trends Over Time")
st.plotly_chart(fig1, use_container_width=True)

# ===============================
# 6. Country-level Analysis
# ===============================
st.subheader("🏳️ Country-Level Analysis")

top_countries = latest.groupby("Country/Region")[["Confirmed","Deaths","Recovered","Active"]].sum().reset_index()
top_confirmed = top_countries.sort_values("Confirmed", ascending=False).head(10)

fig2 = px.bar(top_confirmed, x="Country/Region", y="Confirmed",
              title="Top 10 Countries by Confirmed Cases")
st.plotly_chart(fig2, use_container_width=True)

# ===============================
# 7. Recovery & Fatality Rates
# ===============================
st.subheader("❤️ Recovery & Fatality Rates")

top_countries["RecoveryRate"] = (top_countries["Recovered"] / top_countries["Confirmed"]) * 100
top_countries["FatalityRate"] = (top_countries["Deaths"] / top_countries["Confirmed"]) * 100

rates = top_countries.sort_values("RecoveryRate", ascending=False).head(10)

fig3 = px.bar(rates, x="Country/Region", y="RecoveryRate",
              title="Top 10 Countries by Recovery Rate")
st.plotly_chart(fig3, use_container_width=True)

# ===============================
# 8. Correlation Heatmap
# ===============================
st.subheader("🔗 Correlation Heatmap")

corr = filtered[["Confirmed","Deaths","Recovered","Active"]].corr()
fig, ax = plt.subplots()
sns.heatmap(corr, annot=True, cmap="coolwarm", ax=ax)
st.pyplot(fig)

# ===============================
# 9. Interactive Map
# ===============================
st.subheader("🗺️ Interactive World Map")

fig_map = px.scatter_geo(
    latest,
    lat="Lat", lon="Long",
    hover_name="Country/Region",
    size="Confirmed",
    color="Deaths",
    projection="natural earth",
    title=f"COVID-19 Cases Worldwide ({latest_date.date()})"
)
st.plotly_chart(fig_map, use_container_width=True)
