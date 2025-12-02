import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import base64

# Page config
st.set_page_config(page_title="Trend Cart", layout="wide")
# def get_base64_image(image_path):
#     with open(image_path, "rb") as img_file:
#         return base64.b64encode(img_file.read()).decode()

# img_base64 = get_base64_image("etrendcart.jpg")

# st.markdown(
#     f"""
#     <style>
#     .stApp {{
#         background-image: url("data:image/jpg;base64,{img_base64}");
#         background-size: cover;
#         background-repeat: no-repeat;
#         background-attachment: fixed;
#     }}
#     </style>
#     """,
#     unsafe_allow_html=True
# )
# Load data
@st.cache_data
def load_data():
    mobiles = pd.read_csv("mobile_data.csv")
    laptops = pd.read_csv("laptop_data.csv")
    refrigerators = pd.read_csv("refrigerator_data.csv")
    return mobiles, laptops, refrigerators

mobiles, laptops, refrigerators = load_data()

# Sidebar
with st.sidebar:
    st.header("📂 Navigation")
    category = st.selectbox("Choose a Category", ["Home", "Mobiles", "Laptops", "Refrigerators"])
    st.markdown("---")
    st.markdown("🔍 Analyse market trends.\n📈 Make data-driven decisions.\n\n---\n")

# Home page
if category == "Home":
    
    st.markdown("""
        <link href="https://fonts.googleapis.com/css2?family=Ribeye+Marrow&display=swap" rel="stylesheet">
        <h1 style='font-family: "Ribeye Marrow", cursive; font-size: 48px; '>
            🛒 TrendCart
        </h1>
        """, unsafe_allow_html=True)
    st.subheader("E-Commerce Trend Analyser")
    st.markdown("""
    Welcome to **Trend Cart** — your personal dashboard for analyzing product trends across major electronics like **mobiles**, **refrigerators**, and **laptops**.

    Use the sidebar to navigate through product categories and explore visual insights including:
    - Brand popularity
    - Price distribution
    - Specification trends
    """)

    from newsapi import NewsApiClient
    newsapi = NewsApiClient(api_key="63b3453fca174989b7d7e99cf93ee0e9")  # replace with your key

    st.markdown("## 📰 Latest Tech News")

    # default search
    articles = newsapi.get_everything(
        q="technology",
        language="en",
        sort_by="publishedAt",
        page_size=5
    )

    if articles["status"] == "ok" and articles["articles"]:
        for article in articles["articles"]:
            st.subheader(article["title"])
            if article["urlToImage"]:
                st.image(article["urlToImage"], use_column_width=True)
            st.write(article["description"] if article["description"] else "")
            st.markdown(f"[Read More]({article['url']})")
            st.markdown("---")
    else:
        st.warning("No latest tech news found.")

else:
    # Category Selection
    if category == "Mobiles":
        df = mobiles
        st.title("Mobile Phone Analysis")
        option = st.selectbox("Select Analysis", [
            "Top Brands by Count", "Price Distribution", "RAM Sizes", "RAM vs Price", "ROM vs Price"
        ])
    elif category == "Laptops":
        df = laptops
        st.title("Laptop Analysis")
        option = st.selectbox("Select Analysis", [
            "Top Brands by Count", "Price Distribution", "Average Price by Processor",
            "RAM vs Price", "Storage vs Price", "Reviews vs Price"
        ])
    elif category == "Refrigerators":
        df = refrigerators
        st.title("Refrigerator Analysis")
        option = st.selectbox("Select Analysis", [
            "Compressor Type Distribution", "Stabilizer Type Distribution",
            "Price Distribution", "Average Price by Brand"
        ])

    st.subheader("📊 Data Preview")
    st.dataframe(df.head())
    st.subheader("📈 Visualization")

    col1, col2,col3 = st.columns([1,2,1])
   
    with col2:
        
        fig, ax = plt.subplots(figsize=(6, 4))
        plt.tight_layout()

       
        if 'Prices' in df.columns:
            df['Prices'] = df['Prices'].astype(str).str.replace(r'[^\d.]', '', regex=True)
            df['Prices'] = pd.to_numeric(df['Prices'], errors='coerce')

        
        if option == "Top Brands by Count" and 'Brand Name' in df.columns:
            df['Brand Name'].value_counts().plot(kind='bar', ax=ax, color='skyblue')
            ax.set_title("Top Brands by Count")
            ax.set_ylabel("Count")

        elif option == "Price Distribution":
            df = df.dropna(subset=['Prices'])
            bins = [0, 10000, 20000, 30000, 40000, 50000, 75000, 100000, 150000, 200000]
            labels = ['0-10K', '10K-20K', '20K-30K', '30K-40K', '40K-50K',
                      '50K-75K', '75K-100K', '100K-150K', '150K+']
            df['Price Range'] = pd.cut(df['Prices'], bins=bins, labels=labels, include_lowest=True)
            st.write("Sample cleaned Prices:", df['Prices'].head())
            st.write("Binned Price Ranges:", df['Price Range'].value_counts())
            df['Price Range'].value_counts().sort_index().plot(kind='bar', color='lightcoral', ax=ax)
            ax.set_title("Price Distribution")

        elif option == "RAM Sizes" and 'RAM' in df.columns:
                fig, ax = plt.subplots()
                ram_counts = df['RAM'].value_counts()
                labels = [f"{ram} GB" for ram in ram_counts.index]
                colors = plt.cm.Paired(range(len(ram_counts)))

 
                wedges, texts, autotexts = ax.pie(
                    ram_counts.values,
                    labels=None, 
                    autopct='%1.1f%%', 
                    startangle=90,
                    colors=colors,
                    wedgeprops=dict(width=0.4),
                    textprops={'fontsize': 9}
                )
                ax.legend(
                    handles=wedges,
                    labels=labels,
                    title="RAM Sizes",
                    loc='center left',
                    bbox_to_anchor=(1.05, 0.5),
                    frameon=True,
                    fontsize=10,
                    title_fontsize=11
                )
                ax.axis('equal')
                ax.set_title("RAM Size Distribution (Donut Chart)", fontsize=14)

        elif option == "RAM vs Price" and {'RAM', 'Prices'}.issubset(df.columns):
            df['RAM'] = df['RAM'].astype(str).str.extract(r'(\d+)', expand=False)
            df[['RAM', 'Prices']] = df[['RAM', 'Prices']].apply(pd.to_numeric, errors='coerce')
            df = df.dropna(subset=['RAM', 'Prices'])
            ax.scatter(df['RAM'], df['Prices'], color='dodgerblue', alpha=0.6)
            ax.set_title("RAM vs Price")
            ax.set_xlabel("RAM (GB)")
            ax.set_ylabel("Price")

        elif option == "ROM vs Price" and {'ROM', 'Prices'}.issubset(df.columns):
            df['ROM'] = df['ROM'].astype(str).str.extract(r'(\d+)', expand=False)
            df[['ROM', 'Prices']] = df[['ROM', 'Prices']].apply(pd.to_numeric, errors='coerce')
            df = df.dropna(subset=['RAM', 'Prices'])
            ax.scatter(df['ROM'], df['Prices'], color='dodgerblue', alpha=0.6)
            ax.set_title("ROM vs Price")
            ax.set_xlabel("ROM (GB)")
            ax.set_ylabel("Price")

        elif option == "Average Price by Processor" and 'Processor' in df.columns:
            df.groupby('Processor')['Prices'].mean().sort_values().plot(kind='barh', ax=ax, color='slateblue')
            ax.set_title("Avg Price by Processor")
            ax.set_xlabel("Price")

        elif option == "Storage vs Price" and 'Storage' in df.columns:
            sns.boxplot(x='Storage', y='Prices', data=df, ax=ax, palette='cool')
            ax.set_title("Storage vs Price")

        elif option == "Reviews vs Price" and 'Reviews' in df.columns and 'Prices' in df.columns:
            price_bins = pd.cut(df['Prices'], bins=20)
            review_bins = pd.cut(df['Reviews'], bins=10)
            heatmap_data = df.pivot_table(
                index=price_bins,
                columns=review_bins,
                aggfunc='size',
                fill_value=0
            )
            fig, ax = plt.subplots(figsize=(10, 6))
            sns.heatmap(heatmap_data, cmap='YlOrBr', ax=ax)

            ax.set_title("Heatmap of Reviews vs Prices")
            ax.set_xlabel("Review Ratings (binned)")
            ax.set_ylabel("Price Range (binned)")

        elif option == "Compressor Type Distribution" and 'Compressor Type' in df.columns:
            df['Compressor Type'].value_counts().plot(kind='pie', autopct='%1.1f%%', ax=ax)
            ax.set_title("Compressor Type Distribution")
            ax.set_ylabel("")

        elif option == "Stabilizer Type Distribution" and 'Stabilizer Type' in df.columns:
            df['Stabilizer Type'].value_counts().plot(kind='bar', ax=ax, color='steelblue')
            ax.set_title("Stabilizer Type Distribution")

        elif option == "Average Price by Brand" and 'Brand Name' in df.columns:
            df.groupby('Brand Name')['Prices'].mean().sort_values().plot(kind='barh', ax=ax, color='mediumseagreen')
            ax.set_title("Average Price by Brand")

        st.pyplot(fig)