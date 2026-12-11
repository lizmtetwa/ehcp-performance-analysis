import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="EHCP Performance Analysis",
    page_icon="chart_with_upwards_trend",
    layout="wide",
)

st.title("EHCP Performance Analysis")
st.caption("Upload an approved dataset to review EHCP performance.")


@st.cache_data
def read_upload(uploaded_file):
    if uploaded_file.name.lower().endswith(".csv"):
        return pd.read_csv(uploaded_file)
    return pd.read_excel(uploaded_file)


uploaded_file = st.sidebar.file_uploader(
    "Choose a CSV or Excel file",
    type=["csv", "xlsx", "xls"],
)

if uploaded_file is None:
    st.info("Upload a CSV or Excel file to begin.")
    st.markdown(
        """
        ### Suggested preparation
        - Use aggregated or de-identified data where possible.
        - Include a clear date or reporting-period column.
        - Use consistent categories and avoid duplicate personal identifiers.
        """
    )
    st.stop()

try:
    df = read_upload(uploaded_file)
except Exception as exc:
    st.error(f"Could not read the uploaded file: {exc}")
    st.stop()

if df.empty:
    st.warning("The uploaded file contains no rows.")
    st.stop()

df.columns = df.columns.astype(str)

numeric_columns = df.select_dtypes(include="number").columns.tolist()
all_columns = df.columns.tolist()

st.sidebar.header("Filters")
filter_column = st.sidebar.selectbox(
    "Optional filter column",
    ["None"] + all_columns,
)
filtered_df = df

if filter_column != "None":
    choices = sorted(filtered_df[filter_column].dropna().astype(str).unique().tolist())
    selected = st.sidebar.multiselect(
        f"Values for {filter_column}",
        choices,
        default=choices,
    )
    if selected:
        filtered_df = filtered_df[
            filtered_df[filter_column].astype(str).isin(selected)
        ]

col1, col2, col3 = st.columns(3)
col1.metric("Rows", f"{len(filtered_df):,}")
col2.metric("Columns", len(filtered_df.columns))
col3.metric(
    "Numeric measures",
    len(numeric_columns),
)

st.subheader("Explore data")
tab_overview, tab_chart, tab_export = st.tabs(
    ["Overview", "Chart", "Export"]
)

with tab_overview:
    st.dataframe(filtered_df, use_container_width=True)
    if numeric_columns:
        st.markdown("#### Numeric summary")
        st.dataframe(
            filtered_df[numeric_columns].describe().T,
            use_container_width=True,
        )

with tab_chart:
    if len(all_columns) < 1:
        st.info("No chart columns are available.")
    else:
        chart_col1, chart_col2 = st.columns(2)
        x_axis = chart_col1.selectbox("X axis", all_columns)

        chart_type = chart_col2.radio(
            "Chart type",
            ["Bar", "Line"],
            horizontal=True,
        )

        if numeric_columns:
            y_axis = st.selectbox("Y axis", numeric_columns)
            grouped = (
                filtered_df.groupby(x_axis, dropna=False)[y_axis]
                .mean()
                .reset_index()
            )

            if chart_type == "Bar":
                fig = px.bar(
                    grouped,
                    x=x_axis,
                    y=y_axis,
                    title=f"Average {y_axis} by {x_axis}",
                )
            else:
                fig = px.line(
                    grouped,
                    x=x_axis,
                    y=y_axis,
                    markers=True,
                    title=f"Average {y_axis} by {x_axis}",
                )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Add at least one numeric column to create a chart.")

with tab_export:
    st.download_button(
        "Download filtered data as CSV",
        filtered_df.to_csv(index=False).encode("utf-8"),
        file_name="ehcp_filtered_data.csv",
        mime="text/csv",
    )
