# API samples

GovTow vehicle-search API responses sampled September 18-20, 2025,
copied from the original private OpenTow pipeline repo.

761 records, 348 distinct tows. The same tow appears in multiple daily
samples, so count distinct `Towing_Id` values, never records.

## Redaction

No PII is published here. Before copying, these fields were removed or
replaced consistently across all three files, so repeat-vehicle and
repeat-tow analysis still works:

- `Vehicle_VinNum` replaced with synthetic IDs (`VIN-001`, ...)
- `License_PlateNum` replaced with synthetic IDs (`PLATE-001`, ...)
- `MaskedVin`, owner name/ID fields, phone numbers, tow truck license
  number, and audit actor fields redacted
- House numbers in `Towed_Street_Name` replaced with `XXX`; street
  names kept

Storage lot names and addresses are business details published by the
source and are kept as-is.

Original filenames in the source repo:
`HPDFMTC_VehicleSearch_20250918_1771576275.jsonl`,
`HPDFMTC_VehicleSearch_20250919_1771576213.jsonl`,
`HPDFMTC_VehicleSearch_20250920_1771576162.jsonl`.
