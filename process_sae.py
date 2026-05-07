import openpyxl
import json
import pandas as pd

def process_sae_data(file_path):
    wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
    sheet = wb.active

    data = []
    current_region = None

    # Starting from Row 6 (Tondo) as identified in inspection
    for row in sheet.iter_rows(min_row=6, values_only=True):
        psgc = row[0]
        region_prov = row[1]
        muni_city = row[2]
        pi_2018 = row[3]
        pi_2021 = row[4]
        pi_2023 = row[5]

        # Capture region/province if present
        if region_prov and not muni_city:
            current_region = region_prov
            continue

        if psgc and muni_city:
            data.append({
                "psgc": psgc,
                "region_province": current_region,
                "municipality_city": muni_city,
                "pi_2018": pi_2018,
                "pi_2021": pi_2021,
                "pi_2023": pi_2023
            })

    with open('processed_sae.json', 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Processed {len(data)} municipal records.")

    # Province-level aggregates
    df = pd.DataFrame(data)
    for col in ['pi_2018', 'pi_2021', 'pi_2023']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df['psgc_str'] = df['psgc'].astype(str).str.zfill(6)
    df['province_code'] = df['psgc_str'].str[:4]
    province_df = (
        df.groupby(['province_code', 'region_province'])
        .agg(
            pi_2018=('pi_2018', 'mean'),
            pi_2021=('pi_2021', 'mean'),
            pi_2023=('pi_2023', 'mean'),
            municipality_count=('municipality_city', 'count'),
        )
        .reset_index()
    )
    with open('processed_province.json', 'w') as f:
        json.dump(province_df.to_dict(orient='records'), f, indent=2)
    print(f"Processed {len(province_df)} province records.")

if __name__ == "__main__":
    process_sae_data('REFERENCES/2_2023 SAE_with PSGC_noHUC_06Feb2026.xlsx')
