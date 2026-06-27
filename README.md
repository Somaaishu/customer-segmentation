# 📊 Customer Segmentation & Analytics Dashboard

A web-based customer segmentation app built with Python and Streamlit that uses **RFM Analysis** and **K-Means Clustering** to segment customers into meaningful groups and visualize actionable business insights.

## 🔗 Live Demo
👉 https://customer-segmentation-wuecj4vos7nrpkrcgjgxyx.streamlit.app/

## 📌 Features
- 🔐 Login authentication
- 📂 Upload CSV or Excel dataset
- 📊 Automatic RFM (Recency, Frequency, Monetary) analysis
- 🤖 K-Means clustering (adjustable K from sidebar)
- 📈 Interactive charts and dashboards using Plotly
- 📋 Segment insights with business labels
- 📥 Download segmented data as CSV

## 🧠 How It Works
1. User uploads a retail dataset (CSV or Excel)
2. App auto-detects date, customer, quantity, and price columns
3. Calculates RFM scores for each customer
4. Applies K-Means clustering to segment customers into groups:
   - 🏆 Champions
   - 🔄 Loyal Customers
   - 💤 At Risk
   - ❄️ Lost Customers
5. Displays interactive charts and insights

## 🛠️ Tech Stack
- Python
- Streamlit
- Pandas, NumPy
- Scikit-learn (K-Means)
- Plotly
- OpenPyXL, XlRd

## 📁 Dataset
Works with any retail dataset containing:
- Date column
- Customer ID column
- Quantity column
- Price/Amount column

Example: [Online Retail Dataset (UCI)](https://archive.ics.uci.edu/ml/datasets/online+retail)

## 🚀 Run Locally
```bash
git clone https://github.com/Somaaishu/customer-segmentation.git
cd customer-segmentation
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## 👩‍💻 Developer
**Soma Aishwarya**
- 📧 somaaishwarya424@gmail.com
- 🔗 [GitHub](https://github.com/Somaaishu)
