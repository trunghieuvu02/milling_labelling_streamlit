import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="CSV Milling Labeler", layout="wide")
st.title("🗂️ CSV Milling Operation Labeler")

# 1️⃣ Upload CSV
uploaded = st.file_uploader("Upload a CSV file", type="csv")
if not uploaded:
    st.info("Please upload a CSV to begin.")
    st.stop()

# 2️⃣ Read into DataFrame
df = pd.read_csv(uploaded)

# Ensure we have a Human Label column
label_col = "Human Label"
if label_col not in df.columns:
    df[label_col] = ""

# Initialize session state for labels
if "labels" not in st.session_state or len(st.session_state.labels) != len(df):
    st.session_state.labels = df[label_col].tolist()

# 3️⃣ Show the original data as a table
st.write("### Original Data")
st.dataframe(df)

st.write("---")
st.write("### Review & Label Rows by Description")

# 4️⃣ Loop over each sample, show Description, Model Prediction + Active/Not Milling buttons
for idx, row in df.iterrows():
    st.markdown(f"**Row {idx + 1} Description:**")
    st.write(row.get("Description", ""))

    # Display model prediction highlighted
    pred_col = "result"  # change if your prediction column differs
    prediction = row.get(pred_col, "N/A")
    st.markdown(
        f"**Model Prediction:** <span style='background-color: #fff59d;'>{prediction}</span>",
        unsafe_allow_html=True
    )

    cols = st.columns([1, 1, 2])
    with cols[0]:
        if st.button("✅ Active Milling", key=f"active_{idx}"):
            st.session_state.labels[idx] = "Active Milling"
    with cols[1]:
        if st.button("❌ Not Milling", key=f"notmilling_{idx}"):
            st.session_state.labels[idx] = "Not Milling"
    with cols[2]:
        current = st.session_state.labels[idx] or "_not labeled_"
        st.markdown(f"**Current:** {current}")
    st.write("---")

# 5️⃣ Update DataFrame & show summary
df[label_col] = st.session_state.labels
st.write("### Labeled Data Summary")
st.dataframe(df[["Description", pred_col, label_col]])

# 6️⃣ Download labeled CSV
# Construct download filename based on original filename
original_name = uploaded.name  # e.g., 'AUR_DDR_extractions.csv'
base, ext = os.path.splitext(original_name)
download_filename = f"human_reviewed_{base}.csv"

csv_bytes = df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="📥 Download Labeled CSV",
    data=csv_bytes,
    file_name=download_filename,
    mime="text/csv"
)