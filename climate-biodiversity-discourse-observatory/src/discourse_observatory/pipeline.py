from __future__ import annotations
from pathlib import Path
import json
import re
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import NMF

REQUIRED = {"article_id", "date", "language", "title", "text"}

FRAME_LEXICONS = {
    "climate_urgency": {
        "en": ["climate emergency", "record heat", "extreme heat", "climate crisis", "urgent action", "heatwave", "drought", "flood"],
        "de": ["kl notstand", "rekordhitze", "extreme hitze", "klimakrise", "dringendes handeln", "hitzewelle", "dürre", "hochwasser", "überschwemmung"],
    },
    "climate_scepticism": {
        "en": ["climate hoax", "climate alarmism", "not warming", "climate sceptic", "climate skeptic"],
        "de": ["klimahysterie", "klimapanik", "klimaleugnung", "klimaskepsis"],
    },
    "biodiversity_as_buffer": {
        "en": ["carbon sink", "natural buffer", "ecosystem resilience", "nature-based solution", "wetland restoration", "healthy forests"],
        "de": ["kohlenstoffsenke", "natürlicher puffer", "ökologische resilienz", "naturbasierte lösung", "renaturierung von mooren", "gesunde wälder"],
    },
    "biodiversity_loss": {
        "en": ["biodiversity loss", "species decline", "habitat loss", "species extinction", "ecosystem degradation"],
        "de": ["biodiversitätsverlust", "artensterben", "artenrückgang", "lebensraumverlust", "ökosystemzerstörung"],
    },
    "adaptation_and_resilience": {
        "en": ["climate adaptation", "flood protection", "drought resilience", "early warning", "urban cooling"],
        "de": ["klimaanpassung", "hochwasserschutz", "dürre-resilienz", "frühwarnsystem", "städtische kühlung"],
    },
}

def clean_text(value: object) -> str:
    text = "" if pd.isna(value) else str(value)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def validate_input(df: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"], errors="coerce")
    if out["date"].isna().any():
        raise ValueError("Invalid or missing publication dates found.")
    for col in ["article_id", "language", "title", "text"]:
        out[col] = out[col].fillna("").astype(str).str.strip()
    if (out["article_id"] == "").any():
        raise ValueError("article_id cannot be empty.")
    if (out["title"] == "").any() and (out["text"] == "").any():
        raise ValueError("Each record must contain a title or text.")
    out["language"] = out["language"].str.lower().str[:2]
    out["title_clean"] = out["title"].map(clean_text)
    out["text_clean"] = out["text"].map(clean_text)
    out["document"] = (out["title_clean"] + ". " + out["text_clean"]).str.strip()
    out = out.drop_duplicates(subset=["article_id"], keep="first")
    out = out.drop_duplicates(subset=["document", "date"], keep="first")
    return out.reset_index(drop=True)

def detect_frames(text: str, language: str) -> list[str]:
    text = clean_text(text).lower()
    lang = language.lower()[:2]
    hits = []
    for frame, language_terms in FRAME_LEXICONS.items():
        terms = language_terms.get(lang, [])
        if any(term in text for term in terms):
            hits.append(frame)
    return hits

def load_events(path: Path) -> pd.DataFrame:
    events = pd.read_csv(path)
    events["event_date"] = pd.to_datetime(events["event_date"], errors="raise")
    return events

def match_events(articles: pd.DataFrame, events: pd.DataFrame, window_days: int = 30) -> pd.DataFrame:
    matches = []
    for _, article in articles.iterrows():
        doc = str(article["document"]).lower()
        for _, event in events.iterrows():
            delta = abs((article["date"] - event["event_date"]).days)
            aliases = [x.strip().lower() for x in str(event["keywords"]).split("|") if x.strip()]
            keyword_hit = any(alias in doc for alias in aliases)
            if delta <= window_days and keyword_hit:
                matches.append({
                    "article_id": article["article_id"],
                    "event_id": event["event_id"],
                    "event_name": event["event_name"],
                    "event_date": event["event_date"].date().isoformat(),
                    "days_from_event": int((article["date"] - event["event_date"]).days),
                })
    return pd.DataFrame(matches, columns=["article_id", "event_id", "event_name", "event_date", "days_from_event"])

def fit_topics(texts: list[str], n_topics: int = 4) -> tuple[pd.DataFrame, list[list[str]]]:
    if len(texts) < 2:
        return pd.DataFrame({"topic_id": [0] * len(texts)}), []
    vectorizer = TfidfVectorizer(
        stop_words=["the", "and", "of", "to", "in", "for", "is", "are", "a", "an", "on", "with", "der", "die", "das", "und", "von", "zu", "in", "für", "ist", "sind", "ein", "eine", "auf", "mit", "im", "den", "dem"], max_features=1500, min_df=1,
        ngram_range=(1, 2), token_pattern=r"(?u)\b\w\w+\b"
    )
    matrix = vectorizer.fit_transform(texts)
    actual_topics = max(1, min(n_topics, matrix.shape[0], matrix.shape[1]))
    model = NMF(n_components=actual_topics, random_state=42, init="nndsvda", max_iter=500)
    weights = model.fit_transform(matrix)
    labels = weights.argmax(axis=1)
    terms = vectorizer.get_feature_names_out()
    topic_terms = []
    for topic in model.components_:
        top_idx = topic.argsort()[-8:][::-1]
        topic_terms.append([str(terms[i]) for i in top_idx])
    return pd.DataFrame({"topic_id": labels}), topic_terms

def run_pipeline(input_path: Path, output_dir: Path, n_topics: int = 4) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(input_path)
    articles = validate_input(raw)
    articles["frames"] = articles.apply(
        lambda row: detect_frames(row["document"], row["language"]), axis=1
    )
    articles["month"] = articles["date"].dt.to_period("M").astype(str)
    topic_labels, topic_terms = fit_topics(articles["document"].tolist(), n_topics=n_topics)
    articles["topic_id"] = topic_labels["topic_id"].values

    frame_rows = []
    for _, row in articles.iterrows():
        for frame in row["frames"]:
            frame_rows.append({"article_id": row["article_id"], "month": row["month"], "language": row["language"], "frame": frame})
    frame_long = pd.DataFrame(frame_rows, columns=["article_id", "month", "language", "frame"])
    frame_counts = (frame_long.groupby(["month", "language", "frame"]).size()
                    .reset_index(name="article_count")) if not frame_long.empty else pd.DataFrame(
                        columns=["month", "language", "frame", "article_count"])

    monthly = articles.groupby(["month", "language"]).size().reset_index(name="article_count")
    events_path = input_path.parent / "events.csv"
    if not events_path.exists():
        events_path = Path("data/events.csv")
    events = load_events(events_path)
    event_matches = match_events(articles, events)

    articles.to_csv(output_dir / "cleaned_articles.csv", index=False)
    frame_counts.to_csv(output_dir / "frame_counts.csv", index=False)
    monthly.to_csv(output_dir / "monthly_attention.csv", index=False)
    event_matches.to_csv(output_dir / "event_matches.csv", index=False)
    pd.DataFrame([
        {"topic_id": i, "top_terms": ", ".join(words)}
        for i, words in enumerate(topic_terms)
    ]).to_csv(output_dir / "topic_terms.csv", index=False)

    if not monthly.empty:
        pivot = monthly.pivot(index="month", columns="language", values="article_count").fillna(0)
        ax = pivot.plot(kind="line", marker="o", figsize=(10, 5))
        ax.set_title("Synthetic pilot: monthly article attention")
        ax.set_xlabel("Month")
        ax.set_ylabel("Article records")
        plt.tight_layout()
        plt.savefig(output_dir / "monthly_attention.png", dpi=160)
        plt.close()

    if not frame_counts.empty:
        totals = frame_counts.groupby("frame")["article_count"].sum().sort_values()
        ax = totals.plot(kind="barh", figsize=(9, 5))
        ax.set_title("Seed-lexicon frame hits (exploratory)")
        ax.set_xlabel("Article-frame hits")
        ax.set_ylabel("")
        plt.tight_layout()
        plt.savefig(output_dir / "frame_distribution.png", dpi=160)
        plt.close()

    report = {
        "project": "Climate & Biodiversity Discourse Observatory",
        "n_input_records": int(len(raw)),
        "n_articles": int(len(articles)),
        "n_duplicate_or_repeated_records_removed": int(len(raw) - len(articles)),
        "n_languages": int(articles["language"].nunique()),
        "languages": sorted(articles["language"].unique().tolist()),
        "n_event_matches": int(len(event_matches)),
        "n_topics": int(len(topic_terms)),
        "random_seed": 42,
        "data_status": "synthetic demonstration data; not real news",
        "caveat": "Lexicon hits and event matches are exploratory indicators, not validated measurements or causal effects."
    }
    (output_dir / "run_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
