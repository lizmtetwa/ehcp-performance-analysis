from __future__ import annotations

from pathlib import Path
from typing import IO

import pandas as pd


REQUEST_COLUMNS = {
    "time_period",
    "time_identifier",
    "geographic_level",
    "country_name",
    "la_name",
    "breakdown_topic",
    "breakdown",
    "request_source",
    "request_type",
    "request_outcome",
    "request_count",
}
TIMELINESS_COLUMNS = {
    "time_period",
    "time_identifier",
    "geographic_level",
    "country_name",
    "la_name",
    "breakdown_topic",
    "breakdown",
    "plans_issued_den",
    "plans_issued_within_20_weeks",
    "pc_plans_issued_within_20_weeks",
    "pc_plans_issued_gt20weeks_ltYear",
    "pc_plans_issued_gt_1_year",
}
COMPARISON_YEARS = tuple(range(2019, 2025))
REQUEST_YEARS = tuple(range(2019, 2026))
GEOGRAPHIES = ("Hampshire", "England")


def read_dataset(source: str | Path | IO[bytes] | IO[str]) -> pd.DataFrame:
    """Read a CSV or Excel source without changing the original file."""
    name = str(getattr(source, "name", source)).lower()
    if name.endswith((".xlsx", ".xls")):
        frame = pd.read_excel(source)
    else:
        frame = pd.read_csv(source, encoding="utf-8-sig")
    frame.columns = [str(column).strip() for column in frame.columns]
    if frame.columns.duplicated().any():
        duplicates = frame.columns[frame.columns.duplicated()].tolist()
        raise ValueError(f"Duplicate column names: {', '.join(duplicates)}.")
    return frame


def _validate_columns(frame: pd.DataFrame, required: set[str], label: str) -> None:
    missing = sorted(required.difference(frame.columns))
    if missing:
        raise ValueError(f"{label} is missing required columns: {', '.join(missing)}.")
    if frame.empty:
        raise ValueError(f"{label} has no data rows.")


def _base_rows(
    frame: pd.DataFrame, required: set[str], label: str
) -> pd.DataFrame:
    _validate_columns(frame, required, label)
    cleaned = frame.copy()
    cleaned["time_period"] = pd.to_numeric(
        cleaned["time_period"], errors="coerce"
    )
    if cleaned["time_period"].isna().any():
        raise ValueError(f"{label} contains a missing or invalid reporting year.")
    cleaned["time_period"] = cleaned["time_period"].astype(int)
    return cleaned


def _select_geographies(frame: pd.DataFrame, label: str) -> pd.DataFrame:
    selected = frame[
        (frame["time_identifier"] == "Calendar year")
        & (frame["breakdown_topic"] == frame["breakdown"])
    ].copy()
    selected = selected[
        selected["geographic_level"].isin(["Local authority", "National"])
    ].copy()
    selected["geography"] = selected["geographic_level"].map(
        {"Local authority": "Hampshire", "National": "England"}
    )
    valid_names = (
        ((selected["geography"] == "Hampshire") & (selected["la_name"] == "Hampshire"))
        | (
            (selected["geography"] == "England")
            & (selected["country_name"] == "England")
        )
    )
    if not valid_names.all():
        raise ValueError(f"{label} has inconsistent Hampshire or England labels.")
    return selected


def _validate_annual_rows(
    frame: pd.DataFrame, expected_years: tuple[int, ...], label: str
) -> None:
    key = ["time_period", "geography"]
    duplicates = frame.duplicated(key, keep=False)
    if duplicates.any():
        rows = frame.loc[duplicates, key].sort_values(key)
        details = ", ".join(
            f'{int(row.time_period)} {row.geography}'
            for row in rows.drop_duplicates().itertuples(index=False)
        )
        raise ValueError(
            f"{label} has duplicate annual geography rows ({details}); "
            "they are not summed to avoid double-counting."
        )

    expected = {(year, geography) for year in expected_years for geography in GEOGRAPHIES}
    actual = set(zip(frame["time_period"], frame["geography"]))
    missing = sorted(expected - actual)
    if missing:
        details = ", ".join(f"{year} {geography}" for year, geography in missing)
        raise ValueError(f"{label} is missing expected annual rows: {details}.")


def clean_requests(frame: pd.DataFrame) -> pd.DataFrame:
    """Select and validate the annual total request counts for Hampshire and England."""
    label = "EHCP assessment requests"
    cleaned = _base_rows(frame, REQUEST_COLUMNS, label)
    selected = _select_geographies(cleaned, label)
    selected = selected[
        (selected["request_source"] == "Total")
        & (selected["request_type"] == "Total")
        & (selected["request_outcome"] == "Total")
    ].copy()
    selected = selected[selected["time_period"].isin(REQUEST_YEARS)].copy()

    counts = pd.to_numeric(selected["request_count"], errors="coerce")
    if counts.isna().any() or (counts < 0).any() or (counts % 1 != 0).any():
        raise ValueError("Request counts must be present, non-negative whole numbers.")
    selected["requests"] = counts.astype("int64")
    _validate_annual_rows(selected, REQUEST_YEARS, label)
    return (
        selected[["time_period", "geography", "requests"]]
        .rename(columns={"time_period": "year"})
        .sort_values(["year", "geography"])
        .reset_index(drop=True)
    )


def clean_timeliness(frame: pd.DataFrame) -> pd.DataFrame:
    """Select and validate the annual all-plans 20-week figures."""
    label = "EHCP assessment timeliness"
    cleaned = _base_rows(frame, TIMELINESS_COLUMNS, label)
    selected = _select_geographies(cleaned, label)
    selected = selected[selected["time_period"].isin(COMPARISON_YEARS)].copy()

    count_columns = ["plans_issued_den", "plans_issued_within_20_weeks"]
    for column in count_columns:
        selected[column] = pd.to_numeric(selected[column], errors="coerce")
        if (
            selected[column].isna().any()
            or (selected[column] < 0).any()
            or (selected[column] % 1 != 0).any()
        ):
            raise ValueError(f"{label}: {column} must contain non-negative whole numbers.")

    if (selected["plans_issued_den"] <= 0).any():
        raise ValueError(f"{label}: plans issued denominator must be greater than zero.")
    if (
        selected["plans_issued_within_20_weeks"] > selected["plans_issued_den"]
    ).any():
        raise ValueError(f"{label}: within-20-week counts exceed plans issued.")

    selected["percent_within_20_weeks"] = pd.to_numeric(
        selected["pc_plans_issued_within_20_weeks"], errors="coerce"
    )
    if (
        selected["percent_within_20_weeks"].isna().any()
        or (~selected["percent_within_20_weeks"].between(0, 100)).any()
    ):
        raise ValueError(f"{label}: published percentages must be between 0 and 100.")
    selected["percent_20_weeks_to_1_year"] = pd.to_numeric(
        selected["pc_plans_issued_gt20weeks_ltYear"], errors="coerce"
    )
    selected["percent_over_1_year"] = pd.to_numeric(
        selected["pc_plans_issued_gt_1_year"], errors="coerce"
    )
    for column in ["percent_20_weeks_to_1_year", "percent_over_1_year"]:
        valid = selected[column].dropna().between(0, 100)
        if not valid.all():
            raise ValueError(f"{label}: published percentages must be between 0 and 100.")
    calculated = (
        selected["plans_issued_within_20_weeks"]
        / selected["plans_issued_den"]
        * 100
    )
    if ((calculated - selected["percent_within_20_weeks"]).abs() > 0.11).any():
        raise ValueError(
            f"{label}: published percentages do not reconcile with the counts."
        )

    _validate_annual_rows(selected, COMPARISON_YEARS, label)
    return (
        selected[
            [
                "time_period",
                "geography",
                "plans_issued_den",
                "plans_issued_within_20_weeks",
                "percent_within_20_weeks",
                "percent_20_weeks_to_1_year",
                "percent_over_1_year",
            ]
        ]
        .rename(
            columns={
                "time_period": "year",
                "plans_issued_den": "plans_issued",
            }
        )
        .sort_values(["year", "geography"])
        .reset_index(drop=True)
    )


def build_annual_comparison(
    requests: pd.DataFrame, timeliness: pd.DataFrame
) -> pd.DataFrame:
    """Join dataset-specific annual figures on year and geography, without summing."""
    request_comparison = requests[requests["year"].isin(COMPARISON_YEARS)]
    merged = request_comparison.merge(
        timeliness,
        on=["year", "geography"],
        how="outer",
        validate="one_to_one",
        indicator=True,
    )
    unmatched = merged[merged["_merge"] != "both"]
    if not unmatched.empty:
        details = ", ".join(
            f'{int(row.year)} {row.geography}'
            for row in unmatched[["year", "geography"]].itertuples(index=False)
        )
        raise ValueError(f"Annual datasets do not align for: {details}.")
    return (
        merged.drop(columns="_merge")
        .sort_values(["year", "geography"])
        .reset_index(drop=True)
    )


def build_request_trend(requests: pd.DataFrame) -> pd.DataFrame:
    """Prepare 2019–2024 requests indexed to 2019 = 100 for each geography."""
    trend = requests[requests["year"].isin(COMPARISON_YEARS)].copy()
    trend = trend.sort_values(["geography", "year"])
    baselines = trend[trend["year"] == 2019].set_index("geography")["requests"]
    if set(baselines.index) != set(GEOGRAPHIES) or (baselines <= 0).any():
        raise ValueError("Request trend requires positive 2019 values for both geographies.")
    trend["Index (2019 = 100)"] = trend["requests"] / trend["geography"].map(
        baselines
    ) * 100
    return trend.reset_index(drop=True)


def build_request_volume_chart(requests: pd.DataFrame) -> pd.DataFrame:
    """Prepare absolute annual request counts without summing geographies."""
    return (
        requests[requests["year"].isin(COMPARISON_YEARS)]
        .sort_values(["geography", "year"])
        .reset_index(drop=True)
    )


def build_timeliness_trend(comparison: pd.DataFrame) -> pd.DataFrame:
    """Prepare annual within-20-week rates for the direct comparison period."""
    return comparison[
        ["year", "geography", "percent_within_20_weeks"]
    ].sort_values(["geography", "year"]).reset_index(drop=True)


def build_timeliness_gap(comparison: pd.DataFrame) -> pd.DataFrame:
    """Calculate Hampshire minus England in percentage points, by year."""
    rates = comparison[["year", "geography", "percent_within_20_weeks"]]
    hampshire = rates[rates["geography"] == "Hampshire"].drop(
        columns="geography"
    )
    england = rates[rates["geography"] == "England"].drop(columns="geography")
    gap = hampshire.merge(
        england,
        on="year",
        how="outer",
        suffixes=("_hampshire", "_england"),
        validate="one_to_one",
        indicator=True,
    )
    if not gap["_merge"].eq("both").all():
        raise ValueError("Cannot calculate timeliness gaps without both geographies.")
    gap["Gap (percentage points)"] = (
        gap["percent_within_20_weeks_hampshire"]
        - gap["percent_within_20_weeks_england"]
    )
    return gap.drop(columns="_merge").sort_values("year").reset_index(drop=True)


def build_timing_bands(timeliness: pd.DataFrame) -> pd.DataFrame:
    """Return published timing-band percentages for 2023–2024 only."""
    band_columns = {
        "percent_within_20_weeks": "Within 20 weeks",
        "percent_20_weeks_to_1_year": "Over 20 weeks to one year",
        "percent_over_1_year": "Over one year",
    }
    available = timeliness[timeliness["year"].isin([2023, 2024])]
    bands = (
        available.melt(
            id_vars=["year", "geography"],
            value_vars=list(band_columns),
            var_name="measure",
            value_name="share",
        )
        .dropna(subset=["share"])
        .rename(columns={"measure": "timing_band"})
    )
    bands["timing_band"] = bands["timing_band"].map(band_columns)
    if bands.empty:
        raise ValueError("No published timing-band percentages are available for 2023–2024.")
    if not bands["share"].between(0, 100).all():
        raise ValueError("Timing-band percentages must be between 0 and 100.")
    return bands.sort_values(
        ["year", "geography", "timing_band"]
    ).reset_index(drop=True)


def validation_summary(
    requests: pd.DataFrame | None = None,
    timeliness: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Report the row coverage and duplicate-key validation for cleaned datasets."""
    datasets = [
        ("Assessment requests", requests),
        ("20-week timeliness", timeliness),
    ]
    rows = []
    for label, frame in datasets:
        if frame is None:
            continue
        rows.append(
            {
                "Dataset": label,
                "Annual rows": len(frame),
                "Years": f'{frame["year"].min()}–{frame["year"].max()}',
                "Geographies": ", ".join(sorted(frame["geography"].unique())),
                "Duplicate annual keys": int(
                    frame.duplicated(["year", "geography"]).sum()
                ),
                "Validation": "Passed",
            }
        )
    return pd.DataFrame(rows)

