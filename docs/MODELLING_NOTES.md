# Modelling notes

Written before the final test, so the evaluation rules cannot drift once results are known.

## Scope
- Target: average rent (CMHC Rental Market Survey, Apartment) by survey zone and unit type (studio, 1, 2, 3+ bedroom). The "total" column mixes unit types and is not modelled.
- Zones: the 17 CMHC zones inside the City of Toronto. Suburban zones stay in the database but are not modelled. Caledon has no published rents in any year.

## Data split (by time, never random)
- Train: October 2015 to 2022. Test: October 2023 to 2025.
- Final holdout: October 2026, released after the baselines were built. Scored once, at the end, on the finished model.
- Model settings are chosen on a validation split inside the training years (train 2015-2019, validate 2020-2022).

## Baselines to beat (test 2023-2025, City zones, published rents only)
- Zone premium x metro trend: MAE $94.8, RMSE $137.3, R2 0.916, 4.9% average error
- Last year's rent: MAE $120.7, RMSE $163.1, R2 0.881
- Zone average of training years: MAE $428.7, RMSE $450.3, R2 0.095

## Known limitations
- Data are zone averages, not individual listings. Studio and 3+ bedroom estimates are thin (many suppressed cells, grade c/d).
- Zone names are consistent across years, but the data cannot show whether zone boundaries changed.
- The metro series covers Row / Apartment; the zone files cover Apartment only.
- The metro-trend baseline uses the same-year metro rent, so it estimates a zone's rent given the metro level; it is not a forecast.