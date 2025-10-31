import os
import argparse
import json
import pandas as pd

from ai_edna_pipeline import full_analysis_from_fastq_bytes


def main():
	parser = argparse.ArgumentParser(description="Predict species from FASTQ with novelty/cluster scores and taxonomy enrichment")
	parser.add_argument("--fastq", required=True, help="Path to FASTQ file")
	parser.add_argument("--model", default=os.path.join(os.path.dirname(__file__), "..", "models", "edna_model.pkl"), help="Path to trained classifier pickle")
	parser.add_argument("--labeled_csv", default=None, help="Fallback labeled CSV to train quick model if pickle missing")
	parser.add_argument("--taxonomy", default=None, help="Optional CSV mapping Species to Domain..Genus")
	parser.add_argument("--unknown_threshold", type=float, default=0.7, help="Probability threshold to call a label 'Unknown'")
	parser.add_argument("--k", type=int, default=6, help="k for k-mer features")
	parser.add_argument("--limit", type=int, default=100, help="Process only first N reads (0 = all). Default: 100")
	parser.add_argument("--min_cluster_size", type=int, default=10, help="HDBSCAN/DBSCAN min cluster size for novelty detection")
	parser.add_argument("--no_unknown", action="store_true", help="Force decision to always be the top-1 species (never 'Unknown')")
	parser.add_argument("--out_json", default=None, help="Optional path to save full JSON report")
	parser.add_argument("--out_csv", default=None, help="Optional path to save records table as CSV")
	args = parser.parse_args()

	# Efficiently subsample FASTQ if requested
	if args.limit and args.limit > 0:
		# Each FASTQ record is 4 lines; take first 4*limit lines
		with open(args.fastq, "r", encoding="utf-8", errors="ignore") as f:
			lines = []
			for i, line in enumerate(f):
				if i >= args.limit * 4:
					break
				lines.append(line)
			blob = "".join(lines).encode("utf-8", errors="ignore")
	else:
		with open(args.fastq, "rb") as f:
			blob = f.read()

	report = full_analysis_from_fastq_bytes(
		fastq_bytes=blob,
		classifier_pickle_path=args.model if os.path.exists(args.model) else None,
		labeled_csv_path=args.labeled_csv,
		taxonomy_csv_path=args.taxonomy,
		unknown_threshold=args.unknown_threshold,
		k=args.k,
		min_cluster_size=args.min_cluster_size,
	)

	# Print brief summary
	rec = report["records"]
	# Optionally force decision to top-1 label
	if args.no_unknown and not rec.empty:
		rec.loc[:, "decision"] = rec["predicted_species"]
	print("Total sequences:", len(rec))
	print("Unique predicted species:", rec["predicted_species"].nunique())
	print("Sample (first 5):")
	print(rec.head(5).to_string(index=False))

	if args.out_csv:
		os.makedirs(os.path.dirname(args.out_csv), exist_ok=True)
		rec.to_csv(args.out_csv, index=False)
		print("Saved CSV:", os.path.abspath(args.out_csv))

	if args.out_json:
		payload = {
			"records": rec.to_dict(orient="records"),
			"abundance": report["abundance"].to_dict(orient="records"),
			"biodiversity": report["biodiversity"],
		}
		os.makedirs(os.path.dirname(args.out_json), exist_ok=True)
		with open(args.out_json, "w", encoding="utf-8") as f:
			json.dump(payload, f, indent=2)
		print("Saved JSON:", os.path.abspath(args.out_json))


if __name__ == "__main__":
	main()


