# Data Sources

Every dataset in this project comes from a public, legitimate source.
No listing sites were scraped.

| Dataset | Publisher | URL | Licence | Downloaded |
|---|---|---|---|---|
| Toronto Neighbourhoods (158), GeoJSON, WGS84 | City of Toronto, Social Development, Finance & Administration | https://open.toronto.ca/dataset/neighbourhoods/ | Open Government Licence - Toronto | 2026-11-21 |
| CMHC Rental Market Survey: Average Rent by Bedroom Type by Zone, Toronto CMA, Apartment, each October 2015 to 2025 (each exported as TableExport.csv, saved as cmhc_avg_rent_zone_bedroom_YYYY-10_apartment.csv) | Canada Mortgage and Housing Corporation (CMHC) | https://www03.cmhc-schl.gc.ca/hmip-pimh/en | CMHC Licence Agreement for the Use of Data | 2026-12-04 to 2026-12-05 |
| CMHC Rental Market Survey: Historical Average Rents by Bedroom Type, Toronto CMA, 1990 to 2025, October, Row / Apartment (exported as TableExport.csv, saved as cmhc_hist_avg_rent_bedroom_toronto-cma_1990-2025_october_row-apartment.csv) | Canada Mortgage and Housing Corporation (CMHC) | https://www03.cmhc-schl.gc.ca/hmip-pimh/en | CMHC Licence Agreement for the Use of Data | 2026-11-27 |
| CMHC Rental Market Survey: Average Rent by Bedroom Type by Zone, Toronto CMA, October 2025, Row / Apartment (exported as TableExport.csv, saved as cmhc_avg_rent_zone_bedroom_2025-10_row-apartment.csv; early test export, not used in the model) | Canada Mortgage and Housing Corporation (CMHC) | https://www03.cmhc-schl.gc.ca/hmip-pimh/en | CMHC Licence Agreement for the Use of Data | 2026-11-23 |
| CMHC Rental Market Survey: Vacancy Rates by Bedroom Type by Zone, Toronto CMA, Apartment, each October 2015 to 2025 (each exported as TableExport.csv, saved as cmhc_vacancy_zone_bedroom_YYYY-10_apartment.csv) | Canada Mortgage and Housing Corporation (CMHC) | https://www03.cmhc-schl.gc.ca/hmip-pimh/en | CMHC Licence Agreement for the Use of Data | 2026-12-29 |

CMHC licence: https://www.cmhc-schl.gc.ca/professionals/housing-markets-data-and-research/housing-data/cmhc-licence-agreement-use-of-data (terms as of 2026-11-23, the date of first access).

Neighbourhoods: publisher's data last refreshed Feb 20, 2026.

CMHC export settings (zone files): Primary Rental Market > Average Rent ($) > by Bedroom Type > Survey Zones > Apartment > October of each year, 2015 to 2025.
CMHC export settings (historical file): Primary Rental Market > Average Rent ($) > Historical Time Periods > Row / Apartment > October, 1990 to 2025.

Scope note: the 17 CMHC survey zones inside the City of Toronto are modelled; the 14 suburban zones are kept in the database but flagged. Caledon has no published rents in any year.