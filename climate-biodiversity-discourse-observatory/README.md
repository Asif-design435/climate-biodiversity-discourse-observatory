# Climate & Biodiversity Discourse Observatory

**A reproducible pilot for tracking biodiversity-loss and climate-extreme frames in German and international news discourse.**

This project is designed as a demonstrator for the Leipzig University / BBCe E04-2 doctoral-research topic. It implements a transparent, testable workflow:

1. Load and validate article-level news records.
2. Clean text and remove exact duplicates.
3. Detect interpretable discourse frames using bilingual seed lexicons.
4. Discover corpus-specific themes with TF-IDF + NMF topic modelling.
5. Link articles to documented climate and biodiversity policy events.
6. Aggregate attention by month and language.
7. Export tables, figures, and a machine-readable run report.

> **Important:** The included records are synthetic demonstration examples, not real news articles and not empirical findings. Replace them with legally accessible, documented article-level data before drawing scientific conclusions. The Leipzig Corpora Collection is a useful Leipzig-based resource, but its sentence-level products do not preserve full article-level context; check the licence and permitted use for each selected corpus.

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
python run_pipeline.py --input data/sample_news.csv --output outputs
```

The pipeline runs a lightweight NMF baseline. To change the number of topics:

```bash
python run_pipeline.py --input data/sample_news.csv --output outputs --topics 5
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Outputs

The run creates:

- `outputs/cleaned_articles.csv`
- `outputs/frame_counts.csv`
- `outputs/monthly_attention.csv`
- `outputs/event_matches.csv`
- `outputs/topic_terms.csv`
- `outputs/monthly_attention.png`
- `outputs/frame_distribution.png`
- `outputs/run_report.json`

## Input data schema

CSV columns:

| Column | Required | Description |
|---|---:|---|
| `article_id` | yes | Stable unique record identifier |
| `date` | yes | Publication date, `YYYY-MM-DD` |
| `language` | yes | `de` or `en` in this pilot |
| `source` | no | Publisher/source name |
| `title` | yes | Headline/title |
| `text` | yes | Article text or an appropriately licensed excerpt |
| `url` | no | Canonical article URL |

The code deliberately does not scrape publisher websites. Bring data collected under an appropriate legal basis and terms of use. Store only fields you are permitted to process and share.

## Methodological notes

### Frame detection
The bilingual lexicons are **seed dictionaries**, not validated classifiers. An article can receive multiple frame labels. Lexicon hits are useful for exploratory measurement, but they can miss context, irony, negation, and polysemy. Extend and validate them with a documented annotation protocol.

Frames included:
- `climate_urgency`
- `climate_scepticism`
- `biodiversity_as_buffer`
- `biodiversity_loss`
- `adaptation_and_resilience`

### Topic modelling
The default baseline uses TF-IDF features and non-negative matrix factorisation (NMF). This is intentionally interpretable and lightweight. For the doctoral-level extension, compare it with multilingual sentence embeddings and embedding-based clustering (e.g. BERTopic), and report sensitivity to model, preprocessing, topic number, and random seed.

### Event matching
Events are matched using a transparent date window and keyword aliases. The event file is a curated starting point, not a complete event database. An event match indicates temporal/textual proximity, not causality.

### Validation plan
Before making substantive claims:
1. Build a sampling frame stratified by language, year, source, and detected frame.
2. Write an annotation codebook with inclusion/exclusion rules and examples.
3. Have at least two annotators independently label a suitable subset.
4. Report Krippendorff's alpha or Cohen's kappa as appropriate.
5. Compare automated labels against adjudicated human labels (precision, recall, F1).
6. Conduct robustness checks with alternative lexicons, topic counts, and event windows.

## Research questions

1. How does media attention to biodiversity loss and climate extremes vary over time and between German- and English-language outlets?
2. Which frames co-occur with floods, droughts, and heatwaves?
3. How does discourse change around COP, CBD, and IPCC milestones?
4. Which actors and source types amplify, contest, or connect biodiversity and climate-risk narratives?

## Proposed scale-up architecture

`licensed source ingestion -> metadata harmonisation -> deduplication -> language detection -> multilingual embeddings -> topic/frame tracking -> event matching -> human validation -> dashboards and reproducible reports`

For a 300-million-record corpus, use partitioned Parquet, streaming/batch processing, a vector index where justified, experiment tracking, and distributed compute. Do not load the full corpus into memory.

## Reproducibility

- Fixed random seed for NMF.
- Explicit input schema and validation.
- Versioned event and lexicon files.
- Tests for cleaning, frame detection, and event matching.
- Synthetic data clearly separated from research data.

## Suggested next research upgrades

- Replace synthetic examples with a legally accessible article-level dataset.
- Add language-specific preprocessing and language detection.
- Add multilingual embeddings and BERTopic as a comparative model.
- Add actor extraction and source-level network analysis.
- Evaluate temporal event windows and alternative baselines.
- Add annotation interface and inter-annotator agreement reporting.

## References and data resources

- Leipzig Corpora Collection / Wortschatz API: https://api.wortschatz-leipzig.de/ws/swagger-ui/index.html
- Leipzig Corpora Collection corpus statistics: https://cls.wortschatz-leipzig.de/en
- Text+ registry example for German news corpus: https://registry.text-plus.org/doc/collection/32ecb73d-5772-4f9d-a916-e3e248cd87ce
- UNFCCC COP information: https://unfccc.int/process/bodies/supreme-bodies/conference-of-the-parties-cop
- Copernicus account of July 2021 European flooding: https://climate.copernicus.eu/esotc/2021/flooding-july

## Academic integrity

This repository is a technical pilot prepared to demonstrate a research workflow. It does not claim affiliation with BBCe, Leipzig University, UFZ, or the named supervisors. Do not describe synthetic records as collected media data or claim model performance until you have run a documented evaluation on real, appropriately licensed data.
