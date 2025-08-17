import streamlit as st
import pandas as pd
import numpy as np
from dateutil.relativedelta import relativedelta
from datetime import datetime
import plotly.express as px
from etl.process import (
    load_dataframes,
    compute_category_aggregates,
    compute_manufacturer_aggregates,
    add_growth_rates,
    quarter_str,
)

st.set_page_config(page_title="Vahan Registration Dashboard", page_icon="🚗", layout="wide")

st.title("🚗 Vehicle Registration Trends — Analysis by Supraja")

# ---- Load Data ----
veh_df, mfr_df = load_dataframes(
    vehicle_csv_path="data/sample_vehicle_type.csv",
    manufacturer_csv_path="data/sample_manufacturer.csv",
)

# ---- Sidebar Filters ----
st.sidebar.header("Filters")

# Date range
min_month = pd.to_datetime(min(veh_df['month'].min(), mfr_df['month'].min()))
max_month = pd.to_datetime(max(veh_df['month'].max(), mfr_df['month'].max()))
default_start = max_month - relativedelta(years=1) + relativedelta(months=1)

start_month, end_month = st.sidebar.select_slider(
    "Date Range (month)",
    options=pd.period_range(min_month, max_month, freq="M").to_timestamp().to_list(),
    value=(default_start, max_month),
    format_func=lambda d: d.strftime("%Y-%m"),
)

# Vehicle Categories filter
cat_options = sorted(veh_df["category"].dropna().unique().tolist())
sel_categories = st.sidebar.multiselect(
    "Vehicle Categories",
    options=cat_options,
    default=cat_options  # preselect all categories
)

# Manufacturers filter
mfr_options = sorted(mfr_df["manufacturer"].dropna().unique().tolist())
sel_manufacturers = st.sidebar.multiselect(
    "Manufacturers",
    options=mfr_options,
    default=mfr_options[:6]  # show top 6 by default
)

st.sidebar.markdown('---')
st.sidebar.write("📊 Built by: **Kotturu Supraja**")



# Filter by date & selections
def date_filter(df):
    return df[(df["month"] >= pd.to_datetime(start_month)) & (df["month"] <= pd.to_datetime(end_month))]

veh_df_f = date_filter(veh_df[veh_df["category"].isin(sel_categories)])
mfr_df_f = date_filter(mfr_df[(mfr_df["category"].isin(sel_categories)) & (mfr_df["manufacturer"].isin(sel_manufacturers))])

# ---- Aggregations ----
cat_agg = compute_category_aggregates(veh_df_f)
cat_agg_growth = add_growth_rates(cat_agg, group_cols=["category"])

mfr_agg = compute_manufacturer_aggregates(mfr_df_f)
mfr_agg_growth = add_growth_rates(mfr_agg, group_cols=["category", "manufacturer"])

# ---- KPI Cards ----
st.subheader("Key KPIs")
kpi_cols = st.columns(3)

def kpi_value(df, label):
    if df.empty:
        return 0, np.nan
    latest_month = df["month"].max()
    latest = df[df["month"] == latest_month]["registrations"].sum()
    last_year = latest_month - relativedelta(years=1)
    prev = df[df["month"] == last_year]["registrations"].sum()
    yoy = (latest - prev) / abs(prev) * 100 if prev != 0 else np.nan
    return latest, yoy

total_latest, total_yoy = kpi_value(cat_agg, "Total")
kpi_cols[0].metric("Total Registrations (latest month)", f"{int(total_latest):,}", f"{total_yoy:,.2f}% YoY" if pd.notna(total_yoy) else "—")

cats_show = sel_categories[:2] if len(sel_categories) >= 2 else sel_categories
for i, c in enumerate(cats_show, start=1):
    c_df = cat_agg[cat_agg["category"] == c]
    latest, yoy = kpi_value(c_df, c)
    kpi_cols[min(i,2)].metric(f"{c} (latest)", f"{int(latest):,}", f"{yoy:,.2f}% YoY" if pd.notna(yoy) else "—")

# ---- Category Trend ----
st.subheader("Category Trend & Growth")
if not cat_agg_growth.empty:
    fig = px.line(cat_agg_growth, x="month", y="registrations", color="category", markers=True,
                  color_discrete_sequence=px.colors.qualitative.Set2,
                  title="Monthly Registrations by Category")
    st.plotly_chart(fig, use_container_width=True)

    latest_period = cat_agg_growth["month"].max()
    latest_quarter = quarter_str(latest_period)
    cat_latest = (cat_agg_growth[cat_agg_growth["month"] == latest_period]
                  .groupby("category", as_index=False)[["registrations", "yoy_pct", "qoq_pct"]].sum())
    bubble = px.scatter(cat_latest, x="qoq_pct", y="yoy_pct", size="registrations", color="category",
                        hover_data=["registrations"], title=f"YoY vs QoQ — {latest_period.strftime('%Y-%m')} ({latest_quarter})")
    st.plotly_chart(bubble, use_container_width=True)
else:
    st.info("No category data in the selected range.")

# ---- Manufacturer View ----
st.subheader("Manufacturer Leaderboard")
if not mfr_agg_growth.empty:
    latest_month = mfr_agg_growth["month"].max()
    latest_mfr = mfr_agg_growth[mfr_agg_growth["month"] == latest_month]
    top_mfr = (latest_mfr.groupby(["category", "manufacturer"], as_index=False)["registrations"].sum()
               .sort_values("registrations", ascending=False))

    fig_bar = px.bar(top_mfr, x="manufacturer", y="registrations", color="category",
                     title=f"Top Manufacturers — {latest_month.strftime('%Y-%m')}")
    st.plotly_chart(fig_bar, use_container_width=True)

    st.caption("Tip: Use the sidebar to limit manufacturers for a cleaner trend chart.")
    trend = px.line(mfr_agg_growth, x="month", y="registrations", color="manufacturer", line_group="category",
                    title="Manufacturer Monthly Trend (by selected manufacturers)", markers=True)
    st.plotly_chart(trend, use_container_width=True)
else:
    st.info("No manufacturer data in the selected range.")

# ---- Insights Text ----
st.subheader("Auto‑Generated Insights (for investor readout)")
if not cat_agg_growth.empty:
    latest = cat_agg_growth["month"].max()
    insights = []
    for c in sorted(cat_agg_growth["category"].unique()):
        row = cat_agg_growth[(cat_agg_growth["category"] == c) & (cat_agg_growth["month"] == latest)]
        if not row.empty and pd.notna(row["yoy_pct"].iloc[0]):
            insights.append(f"• **{c}**: {row['yoy_pct'].iloc[0]:.1f}% YoY; {row['qoq_pct'].iloc[0]:.1f}% QoQ in {latest.strftime('%Y-%m')}.")
    if insights:
        st.markdown("\n".join(insights))
    else:
        st.write("Not enough history in the current range to compute YoY/QoQ.")
else:
    st.write("Select a wider date range to see insights.")

st.subheader("My Observation")
st.write("📌 Registrations peak around October–November due to festive season offers, which is useful for investors to plan timing.")

st.markdown("---")
st.caption("Data is illustrative. Replace CSVs with real exports from Vahan.")