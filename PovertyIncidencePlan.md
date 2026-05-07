# Project: Philippines Poverty Incidence Dashboard

## Overview
This project aims to build a visually appealing and interactive dashboard to visualize and analyze poverty incidence in the Philippines using 2023 Full Year Statistics and 2021 Small Area Estimates (SAE).

## Project Instructions
1.  **Data Sources:** Always prioritize data from the `REFERENCES/` directory. Use supplementary PSA data only for context or missing years.
2.  **Tech Stack:** Use **Streamlit** for the dashboard, **Pandas** for data manipulation, and **Plotly** for interactive visualizations.
3.  **Visual Standards:**
    *   Use a professional color palette (PSA-aligned).
    *   Ensure all charts are interactive (hover tooltips, zoomable maps).
    *   Include clear units and source citations on every page.
4.  **Data Integrity:** Cross-check dashboard totals against the `2023 Full Year Poverty Statistics_signed.pdf` report.
5.  **Geography:** Use PSGC (Philippine Standard Geographic Code) for accurate mapping.

## Implementation Plan

### Phase 1: Data Preparation
- [x] Parse `REFERENCES/2_2023 SAE_with PSGC_noHUC_06Feb2026.xlsx` for municipal data.
- [x] Extract regional/national tables from `REFERENCES/2023 Full Year Poverty Statistics_signed.pdf`.
- [x] Clean and merge datasets into a unified format.

### Phase 2: Dashboard Core
- [x] Setup Streamlit layout (Sidebar filters + Main dashboard).
- [x] Implement National & Regional KPI cards.
- [x] Create an interactive comparison view of the Philippines.

### Phase 3: Advanced Analysis
- [x] Add regional comparison charts (2021 vs 2023).
- [x] Implement "Most Improved Regions" analysis.
- [x] Build a searchable Municipal Data Explorer.

### Phase 4: Final Polish
- [x] Add "About the Data" section with definitions (Poverty Threshold, etc.).
- [x] Finalize responsive design and styling.
- [x] **Refinement:** Fixed visibility issues (white-on-white text) and updated broken image links.

### Phase 5: Full Overhaul (2026-05-07)
- [x] Created `data_loader.py` — centralized cached data loading (SAE, regional, GeoJSON).
- [x] Added `requirements.txt`.
- [x] Added Philippines region choropleth map (Tab 1) using Plotly choropleth_mapbox + faeldon 2019 GeoJSON.
- [x] Rewrote CSS strategy — replaced fragile `data-testid` selectors with stable custom `.kpi-card` HTML components.
- [x] Added year selector (2023/2021/2018) driving the map and bar chart.
- [x] Rebuilt Tab 2 with island group comparison, regional scatter plot, and data table with progress bars.
- [x] Rebuilt Tab 3 with search input, summary KPIs, NaN-safe scatter, and top-10 hotspot badges.
- [x] Updated `process_sae.py` to also output `processed_province.json` (province-level aggregates).
- [x] Expanded "About" tab with full definitions, limitations, and citation.
