import streamlit as st
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(
    page_title="Customer Segmentation",
    page_icon="📊",
    layout="wide"
)

def login():
    st.title("📊 Customer Segmentation App")
    st.subheader("Login to continue")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if username and password:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.rerun()
        else:
            st.error("Please enter both username and password")

def calculate_rfm(df):
    df.columns = df.columns.str.strip()
    date_col = next((c for c in df.columns if 'date' in c.lower()), None)
    customer_col = next((c for c in df.columns if 'customer' in c.lower()), None)
    quantity_col = next((c for c in df.columns if 'quantity' in c.lower() or 'qty' in c.lower()), None)
    price_col = next((c for c in df.columns if 'price' in c.lower() or 'amount' in c.lower() or 'total' in c.lower()), None)

    if not all([date_col, customer_col, quantity_col, price_col]):
        st.error(f"Could not detect required columns. Found: {list(df.columns)}")
        return None

    df = df[[date_col, customer_col, quantity_col, price_col]].dropna()
    df.columns = ['InvoiceDate', 'CustomerID', 'Quantity', 'UnitPrice']
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df = df[df['Quantity'] > 0]
    df = df[df['UnitPrice'] > 0]
    df['TotalPrice'] = df['Quantity'] * df['UnitPrice']

    snapshot_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)
    rfm = df.groupby('CustomerID').agg(
        Recency=('InvoiceDate', lambda x: (snapshot_date - x.max()).days),
        Frequency=('InvoiceDate', 'count'),
        Monetary=('TotalPrice', 'sum')
    ).reset_index()
    return rfm

def apply_kmeans(rfm, k=4):
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm[['Recency', 'Frequency', 'Monetary']])
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    rfm['Cluster'] = kmeans.fit_predict(rfm_scaled)

    cluster_summary = rfm.groupby('Cluster')[['Recency', 'Frequency', 'Monetary']].mean()
    labels = {}
    for c in cluster_summary.index:
        r = cluster_summary.loc[c, 'Recency']
        f = cluster_summary.loc[c, 'Frequency']
        m = cluster_summary.loc[c, 'Monetary']
        if r < cluster_summary['Recency'].median() and f > cluster_summary['Frequency'].median():
            labels[c] = '🏆 Champions'
        elif r < cluster_summary['Recency'].median():
            labels[c] = '🔄 Loyal Customers'
        elif m > cluster_summary['Monetary'].median():
            labels[c] = '💤 At Risk'
        else:
            labels[c] = '❄️ Lost Customers'

    rfm['Segment'] = rfm['Cluster'].map(labels)
    return rfm, kmeans.inertia_

def dashboard(rfm):
    st.title("📊 Customer Segmentation Dashboard")
    st.markdown(f"Welcome, **{st.session_state.username}**!")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Customers", f"{len(rfm):,}")
    col2.metric("Avg Recency (days)", f"{rfm['Recency'].mean():.0f}")
    col3.metric("Avg Frequency", f"{rfm['Frequency'].mean():.1f}")
    col4.metric("Avg Monetary (£)", f"{rfm['Monetary'].mean():,.0f}")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        seg_counts = rfm['Segment'].value_counts().reset_index()
        seg_counts.columns = ['Segment', 'Count']
        fig1 = px.pie(seg_counts, names='Segment', values='Count',
                      title='Customer Segments Distribution',
                      color_discrete_sequence=px.colors.qualitative.Set2)
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        fig2 = px.scatter(rfm, x='Recency', y='Monetary',
                          color='Segment', size='Frequency',
                          title='Recency vs Monetary by Segment',
                          color_discrete_sequence=px.colors.qualitative.Set2)
        st.plotly_chart(fig2, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        seg_monetary = rfm.groupby('Segment')['Monetary'].mean().reset_index()
        fig3 = px.bar(seg_monetary, x='Segment', y='Monetary',
                      title='Avg Revenue per Segment',
                      color='Segment',
                      color_discrete_sequence=px.colors.qualitative.Set2)
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        fig4 = px.histogram(rfm, x='Frequency', color='Segment',
                            title='Purchase Frequency Distribution',
                            color_discrete_sequence=px.colors.qualitative.Set2)
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("---")
    st.subheader("📋 Segment Insights")
    for seg in rfm['Segment'].unique():
        seg_data = rfm[rfm['Segment'] == seg]
        with st.expander(f"{seg} — {len(seg_data)} customers"):
            col1, col2, col3 = st.columns(3)
            col1.metric("Avg Recency", f"{seg_data['Recency'].mean():.0f} days")
            col2.metric("Avg Frequency", f"{seg_data['Frequency'].mean():.1f}")
            col3.metric("Avg Monetary", f"£{seg_data['Monetary'].mean():,.0f}")

    st.markdown("---")
    st.subheader("📥 Download Segmented Data")
    csv = rfm.to_csv(index=False).encode('utf-8')
    st.download_button("Download CSV", csv, "segmented_customers.csv", "text/csv")

def main():
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False

    if not st.session_state.logged_in:
        login()
        return

    with st.sidebar:
        st.title("⚙️ Settings")
        st.write(f"Logged in as: **{st.session_state.username}**")
        k = st.slider("Number of Clusters (K)", min_value=2, max_value=8, value=4)
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.rerun()

    st.title("📂 Upload Your Dataset")
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"]
    )

    if uploaded_file:
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file, encoding='unicode_escape')
            else:
                df = pd.read_excel(uploaded_file)

            st.success(f"✅ File uploaded: {uploaded_file.name} — {len(df):,} rows")

            with st.spinner("Calculating RFM..."):
                rfm = calculate_rfm(df)

            if rfm is not None:
                with st.spinner("Running K-Means..."):
                    rfm, inertia = apply_kmeans(rfm, k)
                st.success("✅ Segmentation complete!")
                dashboard(rfm)

        except Exception as e:
            st.error(f"Error processing file: {e}")
    else:
        st.info("👆 Upload a dataset to get started")
        st.markdown("""
        **Expected columns in your dataset:**
        - Date column (InvoiceDate / Date)
        - Customer ID column
        - Quantity column
        - Price column (UnitPrice / Amount)
        """)

if __name__ == "__main__":
    main()