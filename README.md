# Climate & Biodiversity Discourse Observatory

**A small pilot project exploring computational approaches to climate and biodiversity discourse in German- and English-language news.**

I developed this project to practise and demonstrate a research workflow relevant to the study of how news media discuss climate extremes, biodiversity loss, and environmental responses.

The workflow:
1. Loads and checks article records.
2. Cleans text and removes exact duplicates.
3. Identifies possible media frames using German- and English-language seed dictionaries.
4. Explores recurring themes with TF-IDF and NMF topic modelling.
5. Links articles to selected climate and biodiversity events using dates and keywords.
6. Summarises article attention by month and language.
7. Exports tables, charts, and a run report.

**About the sample data:** The repository includes a small synthetic dataset created to test the workflow and illustrate its outputs. It is a technical and methodological pilot, not an analysis of actual news coverage. The frame dictionaries are exploratory and have not been validated against human annotations.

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

To change the number of topics:

```bash
python run_pipeline.py --input data/sample_news.csv --output outputs --topics 5
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Outputs

The pipeline creates:
- `outputs/cleaned_articles.csv`
- `outputs/frame_counts.csv`
- `outputs/monthly_attention.csv`
- `outputs/event_matches.csv`
- `outputs/topic_terms.csv`
- `outputs/monthly_attention.png`
- `outputs/frame_distribution.png`
- `outputs/run_report.json`

## Input data

The input CSV uses these columns:

| Column | Required | Description |
|---|---:|---|
| `article_id` | yes | Unique record identifier |
| `date` | yes | Publication date in YYYY-MM-DD format |
| `language` | yes | `de` or `en` in this pilot |
| `source` | no | Publisher or source |
| `title` | yes | Article headline |
| `text` | yes | Article text or an appropriately licensed excerpt |
| `url` | no | Canonical article URL |

The project does not scrape publisher websites. Any future use of real news data would need to respect the relevant access conditions, copyright, licences, and terms of use.

## Methods

### Media-frame identification

The pilot uses bilingual seed dictionaries to flag five possible frames:
- `climate_urgency`
- `climate_scepticism`
- `biodiversity_as_buffer`
- `biodiversity_loss`
- `adaptation_and_resilience`

These dictionary matches are exploratory indicators, not validated classifications. They can miss context, negation, irony, and differences in word meaning. An article may be assigned more than one frame.

### Topic modelling

The topic-modelling baseline uses TF-IDF features and non-negative matrix factorisation (NMF). It provides an interpretable starting point for exploring recurring terms and themes. Multilingual sentence embeddings and embedding-based approaches such as BERTopic could be examined in a larger study.

### Event matching

Articles are linked to selected events through a date window and keyword aliases. A match indicates a possible temporal and textual connection; it does not establish that an event caused a change in media coverage.

### Validation

A larger empirical study would require a documented annotation guide and human-labelled sample. Automated frame labels could then be compared with independent human annotations using precision, recall, F1, and an appropriate inter-annotator agreement measure, such as Cohen's kappa or Krippendorff's alpha.

## Research questions

1. How does news attention to biodiversity loss and climate extremes vary over time and between German- and English-language outlets?
2. Which media frames appear in coverage of floods, droughts, and heatwaves?
3. How does reporting relate to major COP, CBD, and IPCC milestones?
4. How are biodiversity and climate-risk narratives connected in news discourse?

## Reproducibility

- Fixed random seed for NMF.
- Explicit input schema and data checks.
- Separate event and frame-dictionary files.
- Tests for text cleaning, frame detection, and event matching.
- Sample data clearly identified as synthetic.

## Data resources

- Leipzig Corpora Collection / Wortschatz API: https://api.wortschatz-leipzig.de/ws/swagger-ui/index.html
- Leipzig Corpora Collection corpus statistics: https://cls.wortschatz-leipzig.de/en
- Text+ registry example for a German news corpus: https://registry.text-plus.org/doc/collection/32ecb73d-5772-4f9d-a916-e3e248cd87ce
- UNFCCC Conference of the Parties: https://unfccc.int/process/bodies/supreme-bodies/conference-of-the-parties-cop
- Copernicus report on the July 2021 European floods: https://climate.copernicus.eu/esotc/2021/flooding-july
