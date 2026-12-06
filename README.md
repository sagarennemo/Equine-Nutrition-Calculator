# 🐴 Equine Nutrition Calculator (EquiNutr)

A Python-based equine nutrition calculator that estimates daily energy and nutrient requirements based on weight and workload, and uses linear programming to optimise a complete feed ration from hay and concentrates. This tool helps horse owners, stable managers, and equine nutritionists determine scientifically-based nutritional needs for horses. It can also read the hay's nutrient values directly from a lab's hay analysis report (photo, scan or PDF). Everything is available through a web API (FastAPI) and a web interface (Vue) built on it.

## Features

- **Personalized Nutrition Calculations**: Calculate daily requirements based on:
  - Current and ideal body weight
  - Keeper type (easy, normal, or hard keeper)
  - Gender (stallions have increased requirements)
  - Workload level (maintenance to very hard work)
  - Grain sensitivity and number of concentrate meals per day

- **Advanced Workload Calculator**: Option to calculate custom energy requirements based on specific exercise routines (minutes of walking, trotting, cantering per week)

- **Ration Optimisation**: Uses linear programming (PuLP) to select the smallest practical combination of hay and concentrate feeds that meets the horse's requirements, subject to:
  - Minimum and maximum dry matter intake from hay
  - A calcium-to-phosphorus ratio within a safe range
  - Per-feed and per-meal intake limits
  - Upper bounds on energy and protein to avoid excessive surplus

- **Comprehensive Nutrient Analysis**: Estimates requirements and ration coverage for:
  - Metabolizable Energy (MJ/day)
  - Digestible Crude Protein (DCP)
  - Dry Mass Intake
  - Macrominerals (calcium, phosphorus, magnesium, salt)
  - Microminerals (copper, zinc, manganese, iron, selenium)

- **Source-Grounded Warnings**: Flags energy and protein surplus, and micromineral deficits that concentrates can't reliably solve, with thresholds based on SLU's own feed evaluation tool and industry practice where available

- **Hay Analysis Reading (OCR)**: Reads nutrient values from Swedish hay analysis reports, from photos, scans or PDFs:
  - Straightens and cleans up photos before reading them with Tesseract OCR; PDFs with a text layer are read directly
  - Handles different lab layouts: both columns on one line, separate per-feed and per-dry-matter blocks, or dry matter only
  - Flags values that look wrong instead of using them silently: values outside plausible ranges, per-feed and per-dry-matter columns that disagree, and rows that couldn't be read
  - Fills in typical Swedish forage values for micronutrients when a report doesn't include them, marked as assumed
  - Reports spread over several pages can be uploaded as several images and are read as one report

- **Web API**: A FastAPI backend for the web interface, with endpoints for reading a hay analysis, calculating a ration and listing workload levels. Input is validated before any calculation runs, and invalid input gets a clear error message.

- **Web Interface**: A Vue app that walks through the whole flow: upload the hay analysis, check every read value (anything missing or unusual is marked, and nothing is used until it looks right), describe the horse, and get the ration in kg per day and per meal with how each nutrient's requirement is covered. Works on phones and desktops.
  - The frontend was generated with AI assistance; the backend (API, OCR pipeline, value checks, ration optimiser and tests) is my own work.

- **Interactive CLI**: User-friendly command-line interface with questionnaires and formatted output tables showing required vs. covered nutrients per feed. The CLI uses a built-in example hay analysis; reading reports is available through the API.

## Requirements

- Python 3.10+
- Python packages (installed from `requirements.txt`):
  - pandas, questionary, rich, pulp==3.3.2
  - For the web API: fastapi[standard]
  - For hay analysis reading: opencv-python, numpy, pdfplumber, pdf2image, pytesseract
- For the web interface: [Node.js](https://nodejs.org/) 20+ (packages are installed from `frontend/package.json`)
- System programs used by the hay analysis reading, not installed by `pip`:
  - [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) with Swedish language data
  - [Poppler](https://poppler.freedesktop.org/), used by pdf2image for scanned PDFs

## Installation

1. Clone the repository:

```bash
git clone https://github.com/sagarennemo/Equine-Nutrition-Calculator.git
cd Equine-Nutrition-Calculator
```

2. Install required dependencies:

```bash
pip install -r requirements.txt
```

3. Install Tesseract (with Swedish language data) and Poppler:

```bash
# macOS
brew install tesseract tesseract-lang poppler

# Debian/Ubuntu
sudo apt install tesseract-ocr tesseract-ocr-swe poppler-utils
```

## Usage

### Web App

Start the API in one terminal, from the `src` directory:

```bash
cd src
fastapi dev api.py
```

Start the web interface in a second terminal:

```bash
cd frontend
npm install   # first time only
npm run dev
```

Then open http://localhost:5173. The interface talks to the API at http://127.0.0.1:8000; to use another address, set `VITE_API_URL` in `frontend/.env`.

### Command Line

Run the calculator from the `src` directory:

```bash
cd src
python main.py
```

The program will guide you through a series of questions covering the horse's weight, keeper type, gender, grain sensitivity, number of concentrate meals per day, and workload level, then compute a complete ration.

### Example Output

```
      Ration Result  |  Hay: 12 kg  |  Wheat Bran: 0.5 kg  |  Calcium Carbonate: 0.05 kg  |  Salt: 0.05 kg
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━┓
┃ Nutrient                   ┃ Required ┃ Covered ┃ From Hay ┃ Wheat Bran ┃ Calcium Carbonate ┃ Salt ┃ Coverage % ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━┩
│ Energy (MJ/day)            │       70 │    77.8 │     73.6 │        4.2 │                 0 │    0 │      111.2 │
│ Digestible Protein (g/day) │      420 │     532 │      480 │         52 │                 0 │    0 │      126.7 │
│ Calcium (g/day)            │       30 │      30 │     16.8 │        0.7 │              12.5 │    0 │        100 │
│ Phosphorus (g/day)         │       18 │      18 │     12.8 │        5.2 │                 0 │    0 │        100 │
│ Magnesium (g/day)          │      9.5 │    10.3 │        8 │        2.3 │                 0 │    0 │      108.4 │
│ Salt (g/day)               │       35 │      35 │        4 │        0.3 │                 0 │ 30.7 │        100 │
│ Iron (mg/day)              │      450 │   692.9 │    649.6 │       43.3 │                 0 │    0 │        154 │
│ Manganese (mg/day)         │      450 │   917.6 │    865.6 │         52 │                 0 │    0 │      203.9 │
│ Copper (mg/day)            │      110 │    38.1 │       32 │        6.1 │                 0 │    0 │       34.6 │
│ Zinc (mg/day)              │      450 │   224.9 │    181.6 │       43.3 │                 0 │    0 │         50 │
│ Selenium (mg/day)          │        1 │       0 │        0 │          0 │                 0 │    0 │        4.3 │
└────────────────────────────┴──────────┴─────────┴──────────┴────────────┴───────────────────┴──────┴────────────┘

Warnings:
  This ration assumes concentrate is split across 2 meal(s) per day. Giving it all at once increases the risk of colic or hindgut
disturbances.
  The ration does not meet the requirement for Copper. Supplement with a complete mineral feed to cover this. Note that a mineral feed
also contributes other nutrients, so review the full ration once you have chosen one.
  The ration does not meet the requirement for Zinc. Supplement with a complete mineral feed to cover this. Note that a mineral feed also
contributes other nutrients, so review the full ration once you have chosen one.
  The ration does not meet the requirement for Selenium. Supplement with a complete mineral feed to cover this. Note that a mineral feed
also contributes other nutrients, so review the full ration once you have chosen one.
```

If a ration cannot be calculated for a horse's profile with the available feeds, the program reports the minimum recommended hay amount and explains why a complete ration wasn't possible, recommending professional consultation.

### Web API

Start the API from the `src` directory:

```bash
cd src
fastapi dev api.py
```

The API runs at http://127.0.0.1:8000. Interactive documentation, where every endpoint can be tried from the browser, is at http://127.0.0.1:8000/docs.

| Endpoint | Method | Purpose |
| --- | --- | --- |
| `/health` | GET | Check that the API is running |
| `/workload-levels` | GET | The fixed workload levels and their energy increase in percent |
| `/hay-analysis` | POST | Read a hay analysis report and return the values with their checks |
| `/ration` | POST | Calculate a ration for a horse from confirmed hay values |

A typical flow is to upload the report to `/hay-analysis`, let the user confirm or correct the values, and send the confirmed values to `/ration`.

#### Reading a hay analysis

Upload the report as one or more files (PDF, JPG or PNG, at most 5). Pages uploaded together are read as one report:

```bash
curl -F "files=@test_images/hay_analysis.pdf" http://127.0.0.1:8000/hay-analysis

# A report photographed page by page
curl -F "files=@page_2.jpg" -F "files=@page_3.jpg" http://127.0.0.1:8000/hay-analysis
```

Every nutrient is returned, with the Swedish names used on the reports as keys:

```json
{
  "torrsubstans": {"value": 66.0, "is_normal": true, "defaulted": false},
  "energi": {"value": 9.2, "is_normal": true, "defaulted": false},
  "magnesium": {"value": null, "is_normal": false, "defaulted": false},
  "koppar": {"value": 4.5, "is_normal": true, "defaulted": true}
}
```

- `value` is `null` when the nutrient wasn't found on the report.
- `is_normal` is `false` when the value is missing or looks wrong (see Hay Analysis Checks); the user should confirm or correct it.
- `defaulted` is `true` for typical micronutrient values filled in because the report has none.

#### Calculating a ration

Send the horse and the confirmed hay values (per kg dry matter, same keys as above):

```bash
curl -X POST http://127.0.0.1:8000/ration \
  -H "Content-Type: application/json" \
  -d '{
    "current_weight": 500, "ideal_weight": 500,
    "keeper_type": "normal_keeper", "is_stallion": false,
    "workload_level": "light", "no_grain": false, "meals": 2,
    "hay": {"torrsubstans": 66, "energi": 9.2, "smältbart": 60, "kalcium": 2.1,
            "fosfor": 1.6, "magnesium": 1.0, "natrium": 0.2, "koppar": 4.0,
            "zink": 22.7, "mangan": 108.2, "järn": 81.2}
  }'
```

- `keeper_type`: `easy_keeper`, `normal_keeper` or `hard_keeper`
- `workload_level`: `maintenance`, `light`, `moderate`, `hard`, `very_hard` or `advanced`. With `advanced`, also send `"advanced_workload": {"walk_minutes": 30, "trot_canter_minutes": 20, "days_per_week": 3}`.
- `hay`: dry matter, energy, digestible protein, calcium, phosphorus and magnesium are required. Missing sodium is treated as 0 (salt is added to the ration instead), and missing micronutrients as 0.

The response contains the hay amount (`hay_kg`), the chosen concentrates and their amounts, the coverage of each nutrient (required, covered and from hay) and any warnings.

#### Errors

Invalid input is answered with status `422` and a message saying what is wrong, for example `{"detail": "Missing value for required nutrient: magnesium"}`, or an unsupported file type, a photo too blurry to read, or a negative weight.

### Reading a Hay Analysis from Python

The OCR pipeline can also be used directly from Python, run from the `src` directory:

```python
from ocr.text_extraction import process_all
from ocr.report_parser import extract_nutrients
from ocr.value_checks import check_nutrients
from ocr.hay_builder import fill_micronutrient_defaults, build_hay_analysis

result = process_all(["../test_images/hay_analysis.pdf"])[0]
checked = fill_micronutrient_defaults(check_nutrients(extract_nutrients(result["text"])))
# checked["energi"] -> {"value": 9.2, "is_normal": True, "defaulted": False}

values = {nutrient: entry["value"] for nutrient, entry in checked.items()}
hay = build_hay_analysis(values)  # raises ValueError if a required value is missing
```

Each value comes with `is_normal`, which is `False` when the value is missing or looks wrong, and `defaulted`, which is `True` for typical micronutrient values filled in because the report has none. Flagged values should be confirmed or corrected by the user before building the `HayAnalysis`.

## Project Structure

```
Equine-Nutrition-Calculator/
├── dataset/
│   ├── energy_protein_dry_matter.json  # Energy and protein requirement data
│   ├── macrominerals.csv               # Macromineral requirements
│   ├── microminerals.csv               # Micromineral requirements
│   ├── vitamins.csv                    # Vitamin requirements
│   └── concentrates.csv                # Concentrate feed nutrient database
├── src/
│   ├── api.py                          # Web API (FastAPI): endpoints and request schemas
│   ├── main.py                         # Main application and CLI interface
│   ├── requirement_calculations.py     # Nutrient requirement calculations
│   ├── optimizer.py                    # Linear programming ration optimiser
│   ├── models.py                       # Data models and structures
│   ├── file_reader.py                  # Data loading utilities
│   └── ocr/                            # Hay analysis reading
│       ├── preprocessing.py            # Page detection, straightening and image cleanup
│       ├── text_extraction.py          # Text from PDFs, Tesseract OCR for images
│       ├── report_parser.py            # Finds nutrient rows and their values in the text
│       ├── value_checks.py             # Flags values that are missing or look wrong
│       └── hay_builder.py              # Micronutrient defaults and conversion to HayAnalysis
├── frontend/                           # Web interface (Vue + Vite)
│   └── src/
│       ├── api/client.js               # All calls to the API, including error messages
│       ├── state.js                    # Shared state across the steps
│       ├── nutrients.js                # Nutrient and feed names, units and formatting
│       └── components/                 # Intro, hay analysis, horse and ration views
├── test_images/                        # Real hay analysis reports used by the OCR tests
├── tests/
│   ├── test_file_reader.py             # integration test for load_context()
│   ├── test_requirement_calculations.py # Unit tests for nutrient requirements
│   ├── test_optimizer.py               # Unit and integration tests for the ration optimiser
│   ├── test_ocr_pipeline.py            # End-to-end tests of the OCR pipeline on real reports
│   ├── test_report_parser.py           # Unit tests for matching nutrient names in OCR text
│   ├── test_hay_builder.py             # Unit tests for micronutrient defaults and HayAnalysis conversion
│   └── test_api.py                     # Tests of every API endpoint, including invalid input
├── requirements.txt                    # Project dependencies
└── conftest.py                         # Shared pytest fixture and test helpers
```

## Calculation Methodology

- **Maintenance Energy**: Calculated using metabolic body weight (BW^0.75) with adjustments for keeper type
- **Workload Energy**: Additional energy requirements based on percentage increases or custom exercise calculations
- **Protein Requirements**: Calculated proportionally to total energy needs
- **Minerals & Vitamins**: Scaled based on body weight and workload intensity
- **Ration Optimisation**: A linear program (PuLP) treats hay quantity and each concentrate's quantity as variables, with binary variables indicating whether a feed is used. The objective minimises the number of feeds used, the amount fed, and energy/protein surplus, subject to hard constraints on minimum nutrient coverage, the calcium-to-phosphorus ratio, and maximum practical intake per meal.
- **Hay Analysis Checks**: Each value read from a report is checked in three ways:
  - **Missing**: the nutrient's row wasn't found or couldn't be read
  - **Plausible range**: the value lies within the range found in real forage (see Data Sources)
  - **Column agreement**: on reports with both a per-kg-feed and a per-kg-dry-matter value, their ratio must match the report's dry matter content, with an allowance for rounding that grows for small values

## Testing

Run the tests from the project root, with the virtual environment active:

```bash
pytest
```

The project includes unit and integration tests covering requirement calculations, dataset loading, the ration optimiser, the hay analysis pipeline and the web API. The API tests call every endpoint the way a frontend would, including uploads and invalid input, without starting a server.

OCR is never fully reliable, so the OCR tests don't require every value to be read correctly. They run the pipeline on the real reports in `test_images/` and require that every value is either read correctly or flagged for the user to check, never silently wrong. They also check that correctly read values aren't flagged needlessly, and that each report reads at least as many values correctly as before.

## Workload Levels

| Level          | Energy Increase | Typical Activities                   |
| -------------- | --------------- | ------------------------------------ |
| Maintenance    | 0%              | Pasture, no work                     |
| Light Work     | 25%             | Regular riding                       |
| Moderate Work  | 50%             | School horses, low level competition |
| Hard Work      | 75%             | Intensive training and competition   |
| Very Hard Work | 120%            | Elite level competition, race horses |

## Roadmap

Future enhancements planned:

- Life stage support (pregnancy, lactation, growth)
- User-entered mineral feeds for full micromineral coverage
- Export results to PDF/CSV

## Data Sources

Nutritional requirements and concentrate feed values are based on **"Utfodringsrekommendationer för häst"** (Feeding Recommendations for Horses) and SLU's official feed composition tables, published by the Swedish University of Agricultural Sciences (SLU - Sveriges lantbruksuniversitet). The reference data is stored in the `dataset/` directory and follows established equine nutrition research standards.

Some warning thresholds (energy surplus for normal keepers, maximum voluntary hay intake) are interpolated from related sources and not yet independently verified — these are marked in the code and will be reviewed with an equine nutritionist before any production use.

The plausible ranges used to check hay analysis values come from two sources. Energy and digestible protein ranges are from Jansson (2013). Mineral ranges are the lowest and highest values measured in 124 forage samples from Swedish and Norwegian farms (Müller 2015); the medians from the same study are used as typical micronutrient values when a report doesn't include them.

### References

Jansson, A. (2013), Utfodringsrekommendationer för häst, Sveriges lantbruksuniversitet, accessed 5 Feb 2026, https://pub.epsilon.slu.se/37156/1/jansson-a-20250516.pdf

Müller, C. (2015, edited 2022), Mineraler i grovfoder, HästSverige (SLU & SVA), accessed 10 Nov 2026, https://hastsverige.se/utfodring-och-miljo/grovfoder/mineraler-i-grovfoder/

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the [MIT License](LICENSE).

## Author

**sagarennemo**

- GitHub: [@sagarennemo](https://github.com/sagarennemo)

## Disclaimer

This calculator is designed as an educational tool and starting point for equine nutrition planning. It calculates ration recommendations from standardised requirement formulas; it does not replace individual assessment by a qualified equine nutritionist or veterinarian, especially for horses with special needs, medical conditions, or performance requirements.

The nutritional data is based on Swedish research and standards, which may differ from recommendations in other countries or regions.

Values read from hay analysis reports can be misread by OCR. Always compare them with the report itself before relying on a calculated ration.

---

_Developed with 🐴 for better equine nutrition_
