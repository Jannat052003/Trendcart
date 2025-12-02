import streamlit as st
import pandas as pd
import numpy as np
from streamlit_echarts import st_echarts

st.set_page_config(page_title="Brand vs Reviews — Refrigerator Dataset (ECharts)", layout="wide")

# ---------------------------
# AUTO LOAD CSV (NO UPLOAD)
# ---------------------------
@st.cache_data
def load_csv():
    try:
        df = pd.read_csv("refrigerator_data.csv")   # <-- auto load from local file
    except FileNotFoundError:
        st.error("❌ File 'refrigerator_data.csv' not found in the folder.")
        return None

    df.columns = [c.strip() for c in df.columns]

    # Reviews column
    if "Reviews" in df.columns:
        df["Reviews"] = pd.to_numeric(
            df["Reviews"].astype(str).str.replace(",", "").str.strip(),
            errors="coerce"
        )

    # Brand Name
    if "Brand Name" in df.columns:
        df["Brand"] = df["Brand Name"].astype(str).str.strip()

    # Price
    if "Prices" in df.columns:
        df["Price"] = (
            df["Prices"]
            .astype(str)
            .str.replace("[^0-9.]", "", regex=True)
        )
        df["Price"] = pd.to_numeric(df["Price"], errors="coerce")

    # Product
    if "Product name" in df.columns:
        df["Product"] = df["Product name"]

    return df.dropna(subset=["Reviews"])


# Load automatically
df = load_csv()

if df is None:
    st.stop()

# ---------------------------------------------------
# UI
# ---------------------------------------------------
st.title("📈 Brand vs Reviews — Refrigerator Dataset (ECharts)")
st.write("Dataset loaded automatically from **refrigerator_data.csv**.")


with st.expander("Preview Data"):
    st.dataframe(df.head())

# ---------------------------------------------------
# 1. Average Rating per Brand
# ---------------------------------------------------
st.subheader("1. Average Rating per Brand")

brand_avg = df.groupby("Brand", as_index=False)["Reviews"].mean().sort_values("Reviews", ascending=False)

bar_option = {
    "title": {"text": "Average Review Rating by Brand", "left": "center"},
    "tooltip": {"trigger": "axis"},
    "xAxis": {"type": "category", "data": brand_avg["Brand"].tolist(), "axisLabel": {"rotate": 30}},
    "yAxis": {"type": "value", "name": "Avg Rating"},
    "series": [{
        "type": "bar",
        "data": [round(x, 2) for x in brand_avg["Reviews"].tolist()],
        "label": {"show": True, "position": "top"}
    }]
}

st_echarts(options=bar_option, height="450px")

# ---------------------------------------------------
# 2. Top & Bottom Rated Product per Brand
# ---------------------------------------------------
st.subheader("2. Top & Bottom Rated Product per Brand")

top = df.loc[df.groupby("Brand")["Reviews"].idxmax()][["Brand", "Product", "Reviews"]]
bottom = df.loc[df.groupby("Brand")["Reviews"].idxmin()][["Brand", "Product", "Reviews"]]

col1, col2 = st.columns(2)
with col1:
    st.markdown("### ⭐ Top Product per Brand")
    st.dataframe(top.reset_index(drop=True))
with col2:
    st.markdown("### ❗ Lowest Rated Product per Brand")
    st.dataframe(bottom.reset_index(drop=True))

# ---------------------------------------------------
# 3. Rating Distribution (Boxplot)
# ---------------------------------------------------
st.subheader("3. Rating Distribution per Brand (Boxplot)")

brands = sorted(df["Brand"].unique())
box_data = []

for b in brands:
    vals = df[df["Brand"] == b]["Reviews"].values
    q1, q2, q3 = np.percentile(vals, [25, 50, 75])
    box_data.append([float(vals.min()), float(q1), float(q2), float(q3), float(vals.max())])

box_option = {
    "title": {"text": "Review Rating Distribution"},
    "xAxis": {"type": "category", "data": brands, "axisLabel": {"rotate": 30}},
    "yAxis": {"type": "value"},
    "series": [{"type": "boxplot", "data": box_data}]
}

st_echarts(options=box_option, height="450px")

# ---------------------------------------------------
# 4. Brand Market Share
# ---------------------------------------------------
st.subheader("4. Brand Market Share")

brand_counts = df["Brand"].value_counts().reset_index()
brand_counts.columns = ["Brand", "Count"]

pie_option = {
    "title": {"text": "Brand Market Share", "left": "center"},
    "series": [{
        "type": "pie",
        "radius": "50%",
        "data": [{"name": r["Brand"], "value": int(r["Count"])} for _, r in brand_counts.iterrows()]
    }]
}

st_echarts(options=pie_option, height="450px")

# ---------------------------------------------------
# 5. Price vs Reviews (If available)
# ---------------------------------------------------
if df["Price"].notna().any():
    st.subheader("5. Price vs Reviews (Scatter Plot)")

    data_set = [
        [float(r["Price"]), float(r["Reviews"]), r["Brand"]]
        for _, r in df.dropna(subset=["Price", "Reviews"]).iterrows()
    ]

    scatter_option = {
        "title": {"text": "Price vs Reviews"},
        "xAxis": {"type": "value", "name": "Price (₹)"},
        "yAxis": {"type": "value", "name": "Reviews"},
        "series": [{
            "type": "scatter",
            "symbolSize": 10,
            "data": data_set
        }]
    }

    st_echarts(options=scatter_option, height="450px")
