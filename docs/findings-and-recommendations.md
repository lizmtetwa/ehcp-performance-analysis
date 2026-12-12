# EHCP performance: findings and recommendations

This document summarizes the descriptive findings from the supplied Department for Education annual extracts. See the [methodology](methodology.md) for data selection, calculations, and validation details.

## Scope and method

This analysis uses the supplied Department for Education annual extracts:

- `data/ehcp.csv`: total EHCP assessment requests for Hampshire and England, 2019–2025.
- `data/timeliness_20_week.csv`: plans issued within 20 weeks for Hampshire and England, 2019–2024.

Each dataset is cleaned and validated independently. Annual figures are joined only on year and geography, with a one-to-one join. There is one Hampshire and one England record per year in each selected series. The England total includes Hampshire; England and Hampshire are comparison series and are not added together. Direct comparisons use 2019–2024 only. 2025 appears as demand context and has no timeliness comparison.

## Findings

| Measure | Hampshire | England |
|---|---:|---:|
| Requests, 2019 | 2,038 | 82,329 |
| Requests, 2024 | 3,932 | 154,489 |
| Change in requests, 2019–2024 | +92.9% | +87.6% |
| Within 20 weeks, 2019 | 5.8% | 58.7% |
| Within 20 weeks, 2024 | 41.0% | 45.9% |
| Change in within-20-week rate, 2019–2024 | +35.2 percentage points | −12.8 percentage points |
| Requests, 2025 (separate) | 4,159 | 162,702 |
| Change in requests, 2024–2025 | +5.8% | +5.3% |

- **Assessment demand:** Hampshire's EHCP assessment requests increased from 2,038 in 2019 to 3,932 in 2024, a 92.9% increase (approximately 93%). England's count increased from 82,329 to 154,489 over the same period.
- **Timeliness:** Hampshire's proportion of plans issued within 20 weeks decreased from 75.4% in 2023 to 41.0% in 2024, a decline of 34.4 percentage points. The longer comparison is 5.8% in 2019 to 41.0% in 2024; England moved from 58.7% to 45.9%.
- In 2024, Hampshire's rate was 4.9 percentage points below England's (41.0% versus 45.9%).
- **Timing bands:** Published timing-band data is available for 2023–2024. For Hampshire in 2024, 41.0% of plans were issued within 20 weeks, 58.8% over 20 weeks to one year, and 0.2% over one year.
- The two series measure different stages: requests received and plans issued. Annual aggregate figures do not link individual requests to later plan outcomes and cannot establish that demand caused timeliness changes.
- The 2025 extract reports demand only. It does not support a 2025 comparison of timeliness.

## Recommendations

1. Investigate the Hampshire timeliness movement between 2023 and 2024 with the responsible data and operational teams. Reconcile published percentages, denominators, exception treatment, reporting definitions and any process or recording changes before attributing the change to performance.
2. Track request volumes and the within-20-week rate as separate measures, alongside their own denominators and definitions. Do not combine counts across Hampshire and England or describe their annual association as causal.
3. Use the 2019–2024 period for like-for-like demand/timeliness views; report 2025 request counts separately until a comparable timeliness release is available.
4. For operational explanations, use appropriately governed case-level or capacity data and a defined evaluation design. These aggregate annual extracts alone are not sufficient to test causes.
5. Refresh the dashboard when new official extracts are published, rerun the validation checks, and retain the original source files to support reproducibility.

## Data checks and limitations

The dashboard checks required columns, reporting years, geography labels, annual key uniqueness, non-negative whole-number counts, within-20-week counts against plans issued, and the published percentage against the count ratio (allowing for rounding). Duplicate year/geography rows are rejected rather than summed. Suppressed or unused source fields are not imputed. The source data is annual and descriptive; it does not explain changes, provide uncertainty estimates, or permit causal conclusions.

England's published EHCP timing-band percentages for 2023 total 99.2%, leaving an unexplained difference of 0.8 percentage points. The published values have been retained without adjustment or normalization. The source does not establish the reason for the difference.

## Future Improvements

- Refresh the dashboard when new official Department for Education EHCP statistics become available, and rerun the validation checks.
- Incorporate additional timeliness reporting years when comparable data becomes available, documenting any changes in definitions or methodology.
- Explore workforce capacity, assessment processing times and case-level journey data if appropriately governed datasets become available.
- Consider extending the analysis to other local authorities to support wider geographical comparisons.
