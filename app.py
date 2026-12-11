from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from ehcp_performance.analysis import (
    build_annual_comparison,
    build_request_trend,
    build_request_volume_chart,
    build_timing_bands,
    build_timeliness_gap,
    build_timeliness_trend,
    clean_requests,
    clean_timeliness,
    read_dataset,
    validation_summary,
)


ROOT = Path(__file__).parent
COLORS = {
    "hampshire": "#2563EB",
    "england": "#8B5CF6",
    "positive": "#0D9488",
    "negative": "#E76F51",
    "within_20_weeks": "#0D9488",
    "over_20_weeks_to_1_year": "#F59E0B",
    "over_1_year": "#E76F51",
    "background": "#F8FAFC",
    "heading": "#1E293B",
    "muted": "#64748B",
    "border": "#E2E8F0",
}
GEOGRAPHY_COLORS = {
    "Hampshire": COLORS["hampshire"],
    "England": COLORS["england"],
}
GEOGRAPHY_ORDER = ["Hampshire", "England"]
TIMING_BAND_COLORS = {
    "Within 20 weeks": COLORS["within_20_weeks"],
    "Over 20 weeks to one year": COLORS["over_20_weeks_to_1_year"],
    "Over one year": COLORS["over_1_year"],
}
CHART_FONT = "Inter, ui-sans-serif, system-ui, sans-serif"


def style_figure(figure, title=None):
    figure.update_layout(
        template="plotly_white",
        paper_bgcolor=COLORS["background"],
        plot_bgcolor=COLORS["background"],
        font={"family": CHART_FONT, "color": COLORS["heading"], "size": 13},
        margin={"l": 24, "r": 24, "t": 105, "b": 40},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "font": {"size": 12},
        },
    )
    if title:
        figure.update_layout(
            title={
                "text": title,
                "x": 0.02,
                "xanchor": "left",
                "y": 0.99,
                "yanchor": "top",
                "font": {"size": 17, "color": COLORS["heading"]},
            }
        )
    figure.update_xaxes(showgrid=False, linecolor=COLORS["border"])
    figure.update_yaxes(
        gridcolor=COLORS["border"],
        zerolinecolor=COLORS["border"],
    )
    return figure


st.set_page_config(
    page_title="EHCP Performance Analysis",
    page_icon="chart_with_upwards_trend",
    layout="wide",
)

st.markdown(
    f"""
    <style>
    .stApp {{
        background: {COLORS["background"]};
        color: {COLORS["heading"]};
        font-family: {CHART_FONT};
    }}
    .block-container {{
        max-width: 1440px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }}
    h1, h2, h3 {{
        color: {COLORS["heading"]} !important;
        letter-spacing: -0.025em;
    }}
    [data-testid="stCaptionContainer"] p {{
        color: {COLORS["muted"]};
        line-height: 1.55;
    }}
    [data-testid="stMetric"] {{
        background: #FFFFFF;
        border: 1px solid {COLORS["border"]};
        border-radius: 14px;
        box-shadow: 0 2px 8px rgba(30, 41, 59, 0.05);
        padding: 1rem 1.1rem;
    }}
    [data-testid="stMetricLabel"] p {{
        color: {COLORS["muted"]};
        font-size: 0.9rem;
        font-weight: 600;
    }}
    [data-testid="stMetricValue"] {{
        color: {COLORS["heading"]};
        font-weight: 700;
    }}
    [data-testid="stPlotlyChart"] {{
        background: #FFFFFF;
        border: 1px solid {COLORS["border"]};
        border-radius: 14px;
        padding: 0.5rem;
        margin: 0.45rem 0 1.25rem;
    }}
    [data-testid="stTabs"] button {{
        font-weight: 600;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("EHCP Performance Analysis")
st.caption(
    "Hampshire and England annual EHCP assessment demand and 20-week timeliness."
)

datasets = [
    {
        "key": "requests",
        "title": "EHCP Assessment Requests",
        "period": "2019–2025",
        "filename": "ehcp.csv",
        "default_path": ROOT / "data" / "ehcp.csv",
        "clean": clean_requests,
    },
    {
        "key": "timeliness",
        "title": "EHCP Assessment Timeliness",
        "period": "2019–2024",
        "filename": "timeliness_20_week.csv",
        "default_path": ROOT / "data" / "timeliness_20_week.csv",
        "clean": clean_timeliness,
    },
]

st.sidebar.header("Data sources")
raw_datasets = {}
clean_datasets = {}
for dataset in datasets:
    uploaded_file = st.sidebar.file_uploader(
        f'{dataset["title"]} ({dataset["period"]})',
        type=["csv", "xlsx", "xls"],
        key=f'{dataset["key"]}_upload',
    )
    source = uploaded_file or dataset["default_path"]
    if not uploaded_file and not dataset["default_path"].exists():
        st.sidebar.warning(f'{dataset["filename"]} is not available.')
        continue
    try:
        raw = read_dataset(source)
        clean = dataset["clean"](raw)
    except Exception as exc:
        st.sidebar.error(f'Could not validate {dataset["filename"]}: {exc}')
        continue
    raw_datasets[dataset["key"]] = raw
    clean_datasets[dataset["key"]] = clean

if not clean_datasets:
    st.info(
        "Add the official CSV files to `data/`, or upload them in the sidebar."
    )
    st.stop()

if len(clean_datasets) == len(datasets):
    requests = clean_datasets["requests"]
    timeliness = clean_datasets["timeliness"]
    comparison = build_annual_comparison(requests, timeliness)
    hampshire = comparison[comparison["geography"] == "Hampshire"].set_index("year")
    england = comparison[comparison["geography"] == "England"].set_index("year")
    latest = int(comparison["year"].max())
    demand_2019 = requests[requests["year"] == 2019].set_index("geography")
    demand_2024 = requests[requests["year"] == 2024].set_index("geography")
    demand_2025 = requests[requests["year"] == 2025].set_index("geography")

    st.header("2019–2024 direct comparison")
    metric_cols = st.columns(4)
    metric_cols[0].metric(
        f"{latest} Hampshire requests",
        f'{int(demand_2024.loc["Hampshire", "requests"]):,}',
        f'{(demand_2024.loc["Hampshire", "requests"] / demand_2019.loc["Hampshire", "requests"] - 1) * 100:+.1f}% since 2019',
    )
    metric_cols[1].metric(
        f"{latest} England requests",
        f'{int(demand_2024.loc["England", "requests"]):,}',
        f'{(demand_2024.loc["England", "requests"] / demand_2019.loc["England", "requests"] - 1) * 100:+.1f}% since 2019',
    )
    metric_cols[2].metric(
        f"{latest} Hampshire within 20 weeks",
        f'{hampshire.loc[latest, "percent_within_20_weeks"]:.1f}%',
        f'{hampshire.loc[latest, "percent_within_20_weeks"] - hampshire.loc[2019, "percent_within_20_weeks"]:+.1f} percentage points since 2019',
    )
    metric_cols[3].metric(
        f"{latest} England within 20 weeks",
        f'{england.loc[latest, "percent_within_20_weeks"]:.1f}%',
        f'{england.loc[latest, "percent_within_20_weeks"] - england.loc[2019, "percent_within_20_weeks"]:+.1f} percentage points since 2019',
    )

    hampshire_requests_2019 = int(demand_2019.loc["Hampshire", "requests"])
    hampshire_requests_2024 = int(demand_2024.loc["Hampshire", "requests"])
    hampshire_demand_growth = (
        hampshire_requests_2024 / hampshire_requests_2019 - 1
    ) * 100
    hampshire_timeliness_2023 = hampshire.loc[2023, "percent_within_20_weeks"]
    hampshire_timeliness_2024 = hampshire.loc[2024, "percent_within_20_weeks"]
    hampshire_timeliness_change = (
        hampshire_timeliness_2024 - hampshire_timeliness_2023
    )
    finding_cols = st.columns(2)
    with finding_cols[0]:
        st.markdown("#### Assessment demand")
        st.write(
            f"Hampshire's EHCP assessment requests increased from "
            f"{hampshire_requests_2019:,} in 2019 to {hampshire_requests_2024:,} "
            f"in 2024, a {hampshire_demand_growth:.1f}% increase."
        )
    with finding_cols[1]:
        st.markdown("#### Timeliness")
        st.write(
            f"Hampshire's proportion of plans issued within 20 weeks decreased "
            f"from {hampshire_timeliness_2023:.1f}% in 2023 to "
            f"{hampshire_timeliness_2024:.1f}% in 2024, a "
            f"{abs(hampshire_timeliness_change):.1f} percentage-point decline."
        )
    st.caption(
        "These annual aggregate figures are descriptive and do not show that "
        "increased demand caused the change in timeliness."
    )

    st.subheader("Assessment requests trend")
    st.caption(
        "Indexed to 2019 = 100 for scale-neutral trend comparison. "
        "The England total includes Hampshire and is not added to it."
    )
    indexed = build_request_trend(requests)
    request_fig = px.line(
        indexed,
        x="year",
        y="Index (2019 = 100)",
        color="geography",
        color_discrete_map=GEOGRAPHY_COLORS,
        category_orders={"geography": GEOGRAPHY_ORDER},
        markers=True,
        labels={"year": "Calendar year", "geography": "Geography"},
    )
    style_figure(request_fig, "Assessment requests indexed to 2019")
    request_fig.update_layout(legend_title_text="")
    st.plotly_chart(request_fig, use_container_width=True)
    st.markdown(
        "**What this shows:** Relative request growth, with 2019 set to 100. "
        "**Key finding:** By 2024, Hampshire’s index reached 192.9 (+92.9%) and "
        "England’s 187.6 (+87.6%). **Why it matters:** Comparing indexed growth "
        "helps monitor demand trends across geographies of different sizes; "
        "it does not explain what caused them."
    )

    st.subheader("Annual assessment request counts")
    st.caption(
        "Absolute counts are shown in separate panels because England's total "
        "is much larger than Hampshire's."
    )
    request_volumes = build_request_volume_chart(requests)
    request_count_fig = px.bar(
        request_volumes,
        x="year",
        y="requests",
        text="requests",
        color="geography",
        color_discrete_map=GEOGRAPHY_COLORS,
        category_orders={"geography": GEOGRAPHY_ORDER},
        barmode="group",
        facet_col="geography",
        labels={
            "year": "Calendar year",
            "requests": "Assessment requests",
            "geography": "Geography",
        },
    )
    request_count_fig.update_yaxes(matches=None, showticklabels=True)
    request_count_fig.update_traces(
        texttemplate="%{y:,.0f}",
        textposition="outside",
        cliponaxis=False,
        textfont={"size": 11},
    )
    request_count_fig.for_each_annotation(
        lambda annotation: annotation.update(
            text=annotation.text.replace("Geography=", "")
        )
    )
    style_figure(request_count_fig, "Annual assessment request counts")
    request_count_fig.update_layout(showlegend=False)
    st.plotly_chart(request_count_fig, use_container_width=True)
    st.markdown(
        "**What this shows:** Annual request volumes in separate Hampshire and England "
        "panels. **Key finding:** Hampshire requests rose from 2,038 in 2019 to "
        "3,932 in 2024; England’s total rose from 82,329 to 154,489. "
        "**Why it matters:** Absolute volumes help size demand for service "
        "planning; England includes Hampshire, so the counts are compared, "
        "not added."
    )

    st.subheader("Plans issued within 20 weeks")
    st.caption(
        "Published annual percentage; the denominator is plans issued, not assessment requests."
    )
    timely_fig = px.line(
        build_timeliness_trend(comparison),
        x="year",
        y="percent_within_20_weeks",
        color="geography",
        color_discrete_map=GEOGRAPHY_COLORS,
        category_orders={"geography": GEOGRAPHY_ORDER},
        markers=True,
        labels={
            "year": "Calendar year",
            "percent_within_20_weeks": "Issued within 20 weeks (%)",
            "geography": "Geography",
        },
    )
    timely_fig.update_yaxes(range=[0, 100])
    style_figure(timely_fig, "Plans issued within 20 weeks (%)")
    timely_fig.update_layout(legend_title_text="")
    st.plotly_chart(timely_fig, use_container_width=True)
    st.markdown(
        "**What this shows:** The annual share of issued plans completed within 20 weeks. "
        "**Key finding:** Hampshire’s rate fell from 75.4% in 2023 to 41.0% in "
        "2024; England was 45.9% in 2024. **Why it matters:** The latest "
        "movement warrants performance monitoring and review, but these "
        "aggregate trends do not identify a cause."
    )

    st.subheader("Hampshire vs England timeliness gap")
    st.caption(
        "Difference in published within-20-week rates; positive values mean "
        "Hampshire is above England."
    )
    gap_data = build_timeliness_gap(comparison)
    gap_data["Gap direction"] = gap_data["Gap (percentage points)"].map(
        lambda value: "Above England" if value >= 0 else "Below England"
    )
    gap_fig = px.bar(
        gap_data,
        x="year",
        y="Gap (percentage points)",
        labels={"year": "Calendar year"},
        color="Gap direction",
        color_discrete_map={
            "Below England": COLORS["negative"],
            "Above England": COLORS["positive"],
        },
        category_orders={"Gap direction": ["Below England", "Above England"]},
        text="Gap (percentage points)",
    )
    gap_fig.update_traces(
        texttemplate="%{y:+.1f} pp",
        textposition="outside",
        cliponaxis=False,
        textfont={"size": 11},
    )
    style_figure(gap_fig, "Hampshire minus England: 20-week rate")
    gap_fig.add_hline(y=0, line_color="black", line_width=1)
    gap_fig.update_layout(legend_title_text="")
    st.plotly_chart(gap_fig, use_container_width=True)
    st.markdown(
        "**What this shows:** Hampshire’s within-20-week rate minus England’s, in "
        "percentage points. **Key finding:** The gap moved from −52.9 points in "
        "2019 to +26.3 in 2023, then −4.9 in 2024. **Why it matters:** This "
        "benchmark highlights changes in relative performance for review; "
        "it does not explain why the gap changed."
    )

    st.subheader("Timing of plans issued")
    st.caption(
        "Published share of plans issued in each timing band. The source only "
        "provides these breakdowns for 2023–2024. England's 2023 bands total "
        "99.2%; values are shown as published without normalization."
    )
    timing_bands = build_timing_bands(timeliness)
    timing_bands["label"] = timing_bands["share"].map(
        lambda value: f"{value:.1f}%" if value >= 5 else ""
    )
    timing_fig = px.bar(
        timing_bands,
        x="year",
        y="share",
        text="label",
        color="timing_band",
        color_discrete_map=TIMING_BAND_COLORS,
        category_orders={
            "geography": GEOGRAPHY_ORDER,
            "timing_band": list(TIMING_BAND_COLORS),
        },
        barmode="stack",
        facet_col="geography",
        labels={
            "year": "Calendar year",
            "share": "Plans issued (%)",
            "geography": "Geography",
            "timing_band": "Time to issue",
        },
    )
    timing_fig.update_yaxes(range=[0, 105])
    timing_fig.update_traces(
        textposition="inside",
        insidetextanchor="middle",
        textfont={"color": COLORS["heading"], "size": 11},
    )
    timing_fig.for_each_annotation(
        lambda annotation: annotation.update(
            text=annotation.text.replace("Geography=", "")
        )
    )
    style_figure(timing_fig, "Published share by time to issue")
    timing_fig.update_layout(
        legend={
            "orientation": "h",
            "x": 1,
            "xanchor": "right",
            "y": 1.12,
            "yanchor": "bottom",
            "title_text": "",
        }
    )
    st.plotly_chart(timing_fig, use_container_width=True)
    st.markdown(
        "**What this shows:** Published timing-band shares for 2023–2024. "
        "**Key finding:** In Hampshire, the within-20-week share fell from 75.4% "
        "to 41.0%, while the 20-weeks-to-one-year share rose from 24.6% to "
        "58.8%; England’s over-one-year share rose from 5.1% to 7.2%. "
        "**Why it matters:** The distribution adds context for service review "
        "beyond the headline rate; observed shifts do not establish causes. "
        "England’s 2023 published bands total 99.2% and remain unadjusted."
    )

    st.subheader("Combined annual figures (2019–2024)")
    display_comparison = comparison.rename(
        columns={
            "year": "Year",
            "geography": "Geography",
            "requests": "Assessment requests",
            "plans_issued": "Plans issued",
            "plans_issued_within_20_weeks": "Plans issued within 20 weeks",
            "percent_within_20_weeks": "Within 20 weeks (%)",
        }
    )
    st.dataframe(display_comparison, hide_index=True, use_container_width=True)
    st.download_button(
        "Download combined 2019–2024 annual figures",
        display_comparison.to_csv(index=False).encode("utf-8"),
        file_name="ehcp_annual_comparison_2019_2024.csv",
        mime="text/csv",
    )
    st.warning(
        "Requests and plans issued measure different stages and populations. "
        "This descriptive comparison does not show that demand caused changes "
        "in timeliness."
    )

    st.header("2025 demand (reported separately)")
    demand_2025_cols = st.columns(2)
    for column, geography in zip(demand_2025_cols, ["Hampshire", "England"]):
        value_2025 = int(demand_2025.loc[geography, "requests"])
        value_2024 = int(demand_2024.loc[geography, "requests"])
        change = (value_2025 / value_2024 - 1) * 100
        column.metric(f"{geography} requests in 2025", f"{value_2025:,}")
        column.caption(
            f"{change:+.1f}% from 2024. 2025 timeliness is not present in the supplied dataset."
        )

st.header("Source data, validation and existing exploration")
st.caption(
    "The uploaded source tables are validated and summarized separately. "
    "England and Hampshire rows are never summed together."
)

validation_report = validation_summary(
    clean_datasets.get("requests"),
    clean_datasets.get("timeliness"),
)
st.dataframe(validation_report, hide_index=True, use_container_width=True)

data_tabs = st.tabs(
    [
        dataset["title"]
        for dataset in datasets
        if dataset["key"] in clean_datasets
    ]
)
for tab, dataset in zip(
    data_tabs,
    (dataset for dataset in datasets if dataset["key"] in clean_datasets),
):
    with tab:
        df = clean_datasets[dataset["key"]]
        numeric_columns = df.select_dtypes(include="number").columns.tolist()
        all_columns = df.columns.tolist()
        st.caption(
            f'{dataset["period"]} | Source file: {dataset["filename"]}'
        )
        filter_column = st.selectbox(
            "Optional filter column",
            ["None"] + all_columns,
            key=f'{dataset["key"]}_filter_column',
        )
        filtered_df = df
        if filter_column != "None":
            choices = sorted(
                filtered_df[filter_column].dropna().astype(str).unique().tolist()
            )
            selected = st.multiselect(
                f"Values for {filter_column}",
                choices,
                default=choices,
                key=f'{dataset["key"]}_filter_values',
            )
            if selected:
                filtered_df = filtered_df[
                    filtered_df[filter_column].astype(str).isin(selected)
                ]

        col1, col2, col3 = st.columns(3)
        col1.metric("Rows", f"{len(filtered_df):,}")
        col2.metric("Columns", len(filtered_df.columns))
        col3.metric("Numeric measures", len(numeric_columns))
        overview_tab, chart_tab, export_tab = st.tabs(
            ["Overview", "Chart", "Export"]
        )
        with overview_tab:
            st.dataframe(filtered_df, use_container_width=True)
            if numeric_columns:
                st.markdown("#### Numeric summary")
                st.dataframe(
                    filtered_df[numeric_columns].describe().T,
                    use_container_width=True,
                )
        with chart_tab:
            chart_col1, chart_col2 = st.columns(2)
            x_axis = chart_col1.selectbox(
                "X axis",
                all_columns,
                key=f'{dataset["key"]}_chart_x',
            )
            chart_type = chart_col2.radio(
                "Chart type",
                ["Bar", "Line"],
                horizontal=True,
                key=f'{dataset["key"]}_chart_type',
            )
            if numeric_columns:
                y_axis = st.selectbox(
                    "Y axis",
                    numeric_columns,
                    key=f'{dataset["key"]}_chart_y',
                )
                grouped = (
                    filtered_df.groupby(
                        x_axis, dropna=False, as_index=False
                    )[y_axis]
                    .mean()
                )
                if chart_type == "Bar":
                    figure = px.bar(
                        grouped,
                        x=x_axis,
                        y=y_axis,
                        color_discrete_sequence=[COLORS["hampshire"]],
                        title=f"Average {y_axis} by {x_axis}",
                    )
                else:
                    figure = px.line(
                        grouped,
                        x=x_axis,
                        y=y_axis,
                        color_discrete_sequence=[COLORS["hampshire"]],
                        markers=True,
                        title=f"Average {y_axis} by {x_axis}",
                    )
                style_figure(figure)
                st.plotly_chart(figure, use_container_width=True)
            else:
                st.info("Add at least one numeric column to create a chart.")
        with export_tab:
            st.download_button(
                "Download filtered cleaned data as CSV",
                filtered_df.to_csv(index=False).encode("utf-8"),
                file_name=f'{dataset["key"]}_filtered_cleaned.csv',
                mime="text/csv",
                key=f'{dataset["key"]}_download',
            )
