# Data documentation

This file describes the two raw datasets used in the LEGO price analysis. The raw files must remain unchanged. Any cleaned, filtered, merged or calculated data must be saved in `data/derived/`.

## Analysis scope

- Unit of observation in the LEGO dataset: one Brickset set record.
- Main analysis period: 2006-2025.
- Main market and price variable: United States, using `US_retailPrice`.
- Inflation measure: annual-average US CPI-U for all items.
- Real-price base year: 2025.
- Missing values in the CSV files are represented by empty fields. Missing values must not be treated as zero.

## File 1: `legosets_1970_2025_raw.csv`

### Source and coverage

- Source: the `legosets` data frame from the [`brickset` R package](https://github.com/jbryer/brickset), built from the [Brickset API](https://brickset.com/article/52664/api-version-3-documentation).
- Package release corresponding to this dataset: `brickset` 2026.0.0.
- Original data provider: [Brickset](https://brickset.com/).
- Saved for this project on 24 November 2026.
- Coverage: 21,546 records and 36 variables, with set years from 1970 through 2025.
- The analysis uses only records with `year` between 2006 and 2025.

Brickset notes that `rating` and `reviewCount` may become out of date or inaccurate, while most other variables are relatively static. Retail-price fields are nominal listed retail prices in the local currency, not resale-market prices or observed transaction prices.

### Variable dictionary

| Variable | Type | Description |
|---|---|---|
| `setID` | Integer | Brickset's internal identifier for the set record. It is unique in this file and is the preferred record identifier. |
| `number` | Text | LEGO set number without the variant suffix. Treat it as text because set numbers are identifiers, not quantities. |
| `numberVariant` | Integer | Variant suffix associated with the set number. The full set number is commonly represented as `{number}-{numberVariant}`. |
| `name` | Text | Name of the LEGO set or product. Names are not necessarily unique. |
| `year` | Integer | Year assigned to the set by Brickset. This is the year used for the 2006-2025 filter and CPI merge. |
| `theme` | Text | Brickset theme assigned to the set, such as City, Star Wars or Technic. |
| `themeGroup` | Text | Broader Brickset grouping that contains related themes. |
| `subtheme` | Text | More detailed subdivision within a theme. May be missing. |
| `category` | Text | Brickset product category. Values in this file include Normal, Book, Collection, Extended, Gear, Other and Random. |
| `released` | Boolean | Brickset indicator showing whether the product was released. Stored as `TRUE` or `FALSE`. |
| `pieces` | Integer | Number of LEGO pieces/elements recorded for the set. This is not strictly a count of traditional rectangular bricks. Missing piece counts do not mean zero pieces. |
| `minifigs` | Integer | Number of minifigures recorded for the set. Missing values do not necessarily mean that the set contains no minifigures. |
| `bricksetURL` | Text/URL | URL of the set's page on Brickset. |
| `rating` | Numeric | Aggregate Brickset rating for the set. A value of zero may indicate that no usable rating is available. The package documentation warns that ratings may be out of date or inaccurate. |
| `reviewCount` | Integer | Number of reviews recorded by Brickset. The package documentation warns that this field may be out of date or inaccurate. |
| `packagingType` | Text | Recorded packaging type, such as Box, Polybag, Foil pack or Tub. May be unspecified. |
| `availability` | Text | Recorded distribution or availability category, such as Retail, LEGO exclusive, Promotional or Educational. May be unspecified or unknown. |
| `agerange_min` | Integer | Minimum recommended age recorded for the set. May be missing and should be checked for unusual values before use. |
| `thumbnailURL` | Text/URL | URL of a thumbnail image of the set. May be missing. |
| `imageURL` | Text/URL | URL of a larger image of the set. May be missing. |
| `US_retailPrice` | Numeric, USD | Nominal US retail/list price recorded by Brickset. This is the principal price variable. Missing values mean that no US price is recorded. It is not a current resale price. |
| `US_dateFirstAvailable` | Date | First recorded date on which the set was available through LEGO.com in the United States. May be missing and is not necessarily identical to the set's `year`. |
| `US_dateLastAvailable` | Date | Last recorded date on which the set was available through LEGO.com in the United States. May be missing. |
| `UK_retailPrice` | Numeric, GBP | Nominal UK retail/list price recorded by Brickset. |
| `UK_dateFirstAvailable` | Date | First recorded LEGO.com availability date in the United Kingdom. May be missing. |
| `UK_dateLastAvailable` | Date | Last recorded LEGO.com availability date in the United Kingdom. May be missing. |
| `CA_retailPrice` | Numeric, CAD | Nominal Canadian retail/list price recorded by Brickset. |
| `CA_dateFirstAvailable` | Date | First recorded LEGO.com availability date in Canada. May be missing. |
| `CA_dateLastAvailable` | Date | Last recorded LEGO.com availability date in Canada. May be missing. |
| `DE_retailPrice` | Numeric, EUR | Nominal German retail/list price recorded by Brickset. |
| `DE_dateFirstAvailable` | Date | First recorded LEGO.com availability date in Germany. May be missing. |
| `DE_dateLastAvailable` | Date | Last recorded LEGO.com availability date in Germany. May be missing. |
| `height` | Numeric | Recorded package-height field from Brickset. It is frequently missing. The R-package documentation does not explicitly state its units, so it should not be used without separately verifying the unit and meaning. |
| `width` | Numeric | Recorded package-width field from Brickset. It is frequently missing. The R-package documentation does not explicitly state its units, so it should not be used without separately verifying the unit and meaning. |
| `depth` | Numeric | Recorded package-depth field from Brickset. It is frequently missing. The R-package documentation does not explicitly state its units, so it should not be used without separately verifying the unit and meaning. |
| `weight` | Numeric | Recorded package-weight field from Brickset. It is frequently missing. The R-package documentation does not explicitly state its units, so it should not be used without separately verifying the unit and meaning. |

### Important limitations

- A Brickset record is not necessarily a standard boxed building set. The file also contains books, gear, promotional items and other categories. Any category exclusions must be reported and justified.
- `setID` is unique, but `number`, `name`, theme and subtheme are not necessarily unique.
- Missing prices, piece counts and minifigure counts are not zeros.
- Historical coverage is incomplete for several fields, including prices, pieces, availability dates, dimensions, weight, ratings and reviews.
- `pieces` counts LEGO elements as recorded by the source; it should not be described as the number of conventional bricks.
- Retail-price fields are nominal local-currency values. They must not be compared across countries without appropriate currency and inflation treatment.
- Theme and category classifications are Brickset classifications and may change or be applied differently across products and years.
- The data are observational and cannot by themselves establish why prices changed.

## File 2: `US_CPI_Index.csv`

### Source and coverage

- Series: Consumer Price Index for All Urban Consumers, All Items in U.S. City Average.
- FRED series ID: [`CPIAUCNS`](https://fred.stlouisfed.org/series/CPIAUCNS).
- Original source: [U.S. Bureau of Labor Statistics](https://data.bls.gov/timeseries/CUUR0000SA0?years_option=all_years).
- BLS series ID: `CUUR0000SA0`.
- Seasonal adjustment: not seasonally adjusted.
- Units: index, 1982-1984 = 100.
- Frequency used in this project: annual, calculated as the average of the available monthly observations in each calendar year.
- Coverage: 20 rows, one for every year from 2006 through 2025.
- Saved for this project on 24 November 2026.

The initial FRED download contained an empty value for 2025. Before the analysis began, the 2025 row was completed with the official BLS annual-average value of `321.943`. BLS reports this 2025 annual average from the available monthly observations.

### Variable dictionary

| Variable | Type | Description |
|---|---|---|
| `observation_date` | Date | Annual period label stored as `1/1/YYYY`. It identifies the calendar year and does not mean that the CPI value is a January-only observation. Extract the calendar year before merging with the LEGO data. |
| `CPIAUCNS` | Numeric | Annual-average CPI-U index for all items in the U.S. city average, not seasonally adjusted, with 1982-1984 = 100. |

### Inflation adjustment

For a set released in year `t`, express its nominal US retail price in 2025 dollars as:

```text
real_price_2025 = US_retailPrice * (CPI_2025 / CPI_t)
```

where `CPI_2025` is `321.943` and `CPI_t` is the annual CPI value matched to the set's `year`.

For observations with a valid positive piece count:

```text
real_price_per_piece_2025 = real_price_2025 / pieces
```

### Important limitations

- CPI-U measures general consumer-price inflation and is not specific to toys or LEGO products.
- Annual averages are appropriate here because the main LEGO dataset provides a release year for every record but does not provide a precise comparable launch date for every set.
- CPI values are index levels, not annual percentage inflation rates.
- The 2025 value must be retained as `321.943` when reproducing the supplied project data.

## Raw-data handling rules

- Do not edit, overwrite, rename or delete either file in `data/raw/`.
- Perform parsing, filtering, type conversion and merging in scripts saved in `src/`.
- Save all derived files in `data/derived/`.
- After every filter, merge, drop or deduplication, report the number of rows before and after and explain the reason.
- Record all exclusions and analytical choices.
