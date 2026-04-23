import streamlit as st
import pandas as pd
from services.citation import prepare_table

def render_citation_section(file_path):

    st.markdown("### 🔍 Cite Matching Section")

    # ✅ Selection
    selection = st.radio(
        "Select Comparison Type",
        ["Matches", "Missing", "Contradictions"],
        index=0
    )

    # ✅ Consistent session state (ALL lists)
    if "matches_state" not in st.session_state:
        st.session_state.matches_state = []

    if "missing_state" not in st.session_state:
        st.session_state.missing_state = []

    if "contradictions_state" not in st.session_state:
        st.session_state.contradictions_state = []

    # ---- Generate table ----
    data = prepare_table(
        selection,
        st.session_state.matches_state,
        st.session_state.missing_state,
        st.session_state.contradictions_state,
        file_path
    )

    # ✅ Handle empty data safely
    if not data:
        st.warning("⚠️ No data available. Please process documents first.")
        return

    # Convert to DataFrame
    df = pd.DataFrame(data)

    # Ensure expected columns exist
    expected_cols = ["Type", "Reference", "Target"]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = ""

    df = df[expected_cols]

    # ---- Display Table ----
    st.dataframe(
        df,
        use_container_width=True,
        height=500
    )

    # ---- Expanders (limit for performance) ----
    max_rows = 50  # 🔥 prevent UI lag

    for i, row in df.head(max_rows).iterrows():
        with st.expander(f"{row['Type']} - Clause {i+1}"):

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### Reference")
                st.write(row["Reference"])

            with col2:
                st.markdown("### Target")
                st.write(row["Target"])

    # ✅ Inform user if truncated
    if len(df) > max_rows:
        st.info(f"Showing first {max_rows} results out of {len(df)}")