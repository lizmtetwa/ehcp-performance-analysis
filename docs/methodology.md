# EHCP performance analysis: methodology

## Data sources and coverage

The dashboard uses the supplied Department for Education annual CSV extracts:

- [`data/ehcp.csv`](../data/ehcp.csv): EHCP assessment requests for Hampshire and England, 2019–2025.
- [`data/timeliness_20_week.csv`](../data/timeliness_20_week.csv): assessment timeliness for Hampshire and England, 2019–2024.

The request and timeliness files are separate series with different measures and denominators. The England national total includes Hampshire; the geographies are compared and are never added together.

## Selection and cleaning

Each dataset is validated independently. The analysis selects calendar-year records where the breakdown topic and breakdown identify the overall total. It then selects Hampshire local-authority records and England national records, checking that the geography names agree with those levels.

For assessment requests, the analysis selects total request source, request type, and outcome rows. Request counts must be present, non-negative whole numbers. The complete 2019–2025 series is retained.

For timeliness, the analysis uses the published plans-issued denominator, within-20-week count, and within-20-week percentage. Counts must be present non-negative whole numbers, the denominator must be greater than zero, and the within-20-week count cannot exceed the denominator. The published percentage must be between 0 and 100 and reconcile with the count ratio within 0.11 percentage points, allowing for rounding. The timing-band percentages are retained as published; missing values are not imputed.

Both series must contain exactly one selected record for every expected year and geography. Duplicate year/geography records are rejected rather than summed. Missing expected records, invalid years, inconsistent geography labels, missing required columns, and duplicate column names also fail validation.

## Comparison and calculations

Direct demand and timeliness comparisons cover 2019–2024, the years available in both files. The 2025 request counts are shown separately and are not compared with timeliness.

The cleaned annual datasets are joined on year and geography with a one-to-one constraint. The join must match all expected year/geography pairs; unmatched rows are reported as an error.

The dashboard derives the following chart measures:

- **Indexed requests:** annual requests divided by the geography's 2019 request count, multiplied by 100. Each geography has its own 2019 baseline of 100.
- **Request counts:** the published annual counts, shown in separate panels to make the different scales readable.
- **Within-20-week rate:** the published percentage of issued plans completed within 20 weeks. The denominator is plans issued, not assessment requests.
- **Timeliness gap:** Hampshire's published within-20-week rate minus England's rate, in percentage points.
- **Timing bands:** published shares for plans issued within 20 weeks, over 20 weeks to one year, and over one year, available for 2023–2024. Published percentages are not normalized.

Percentage-point changes are differences between percentages. Percent growth in requests is calculated as `(later count / earlier count - 1) × 100`.

## Validation and reproducibility

The app displays a validation summary for the cleaned datasets. Automated tests cover the expected annual coverage, one-to-one comparison, request trend and volume outputs, timeliness rates and gap, timing-band data, and rejection of duplicate rows or invalid timeliness counts. Run the tests from the repository root with:

```bash
python -m unittest discover -s tests
```

Original source CSVs are kept intact in `data/`; cleaned analysis tables are derived at runtime. The sidebar also accepts CSV or Excel files for the current session, which are passed through the same dataset-specific validation.

## Interpretation limits

Requests received and plans issued measure different stages and populations. These annual aggregates do not link an individual request to a later plan outcome, so association or co-movement between the series does not establish cause and effect. The sources do not provide operational explanations, uncertainty estimates, or a basis for causal conclusions.

England's published EHCP timing-band percentages for 2023 total 99.2%, leaving an unexplained difference of 0.8 percentage points. The published values have been retained without adjustment or normalization.
