import argparse
from pathlib import Path
from discourse_observatory.pipeline import run_pipeline

def main():
    parser = argparse.ArgumentParser(description="Run the Climate & Biodiversity Discourse Observatory.")
    parser.add_argument("--input", default="data/sample_news.csv")
    parser.add_argument("--output", default="outputs")
    parser.add_argument("--topics", type=int, default=4)
    args = parser.parse_args()
    report = run_pipeline(Path(args.input), Path(args.output), n_topics=args.topics)
    print(f"Completed. Processed {report['n_articles']} records.")
    print(f"Outputs: {Path(args.output).resolve()}")

if __name__ == "__main__":
    main()
