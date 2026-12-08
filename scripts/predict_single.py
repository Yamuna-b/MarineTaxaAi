import os
import argparse
import json
import pandas as pd

from ai_edna_pipeline import (
	KnownSpeciesClassifier,
	clean_sequence,
	load_species_taxonomy,
	enrich_records_with_taxonomy,
	DEFAULT_TAXONOMY,
)


def read_first_fastq_sequence(path: str) -> str:
	from ai_edna_pipeline import clean_sequence as _clean
	with open(path, "r", encoding="utf-8", errors="ignore") as f:
		while True:
			id_line = f.readline()
			if not id_line:
				return ""
			seq_line = f.readline()
			# skip plus and qual but we don't need to read them if not available
			_ = f.readline(); _ = f.readline()
			seq = _clean(seq_line.strip())
			if seq:
				return seq

def read_first_fasta_sequence(path: str) -> str:
	seq = []
	with open(path, "r", encoding="utf-8", errors="ignore") as f:
		for line in f:
			if line.startswith(">"):
				if seq:
					break
				else:
					continue
			seq.append(line.strip())
	joined = "".join(seq)
	return clean_sequence(joined)


def read_plain_sequence_file(path: str) -> str:
	with open(path, "r", encoding="utf-8", errors="ignore") as f:
		for line in f:
			seq = clean_sequence(line.strip())
			if seq:
				return seq
	return ""


def main():
	parser = argparse.ArgumentParser(description="Predict species for a single DNA sequence with taxonomy")
	group = parser.add_mutually_exclusive_group(required=True)
	group.add_argument("--seq", help="Raw DNA sequence (A/T/C/G)")
	group.add_argument("--seq_file", help="Text file containing a single raw DNA sequence (first non-empty line)")
	group.add_argument("--fastq", help="Path to FASTQ file; only the first read is used")
	group.add_argument("--fasta", help="Path to FASTA file; only the first record is used")
	parser.add_argument("--model", default=os.path.join(os.path.dirname(__file__), "..", "models", "edna_model.pkl"), help="Path to trained classifier pickle")
	parser.add_argument("--taxonomy", default=None, help="Optional taxonomy CSV to enrich result")
	parser.add_argument("--unknown_threshold", type=float, default=0.7, help="Probability threshold to label decision as Unknown")
	parser.add_argument("--explain", action="store_true", help="Print top candidate class probabilities and contributing k-mer attributions")
	parser.add_argument("--out_json", default=None, help="Optional output JSON path")
	args = parser.parse_args()

	seq = args.seq
	if not seq and args.seq_file:
		seq = read_plain_sequence_file(args.seq_file)
	if not seq and args.fastq:
		seq = read_first_fastq_sequence(args.fastq)
	if not seq and args.fasta:
		seq = read_first_fasta_sequence(args.fasta)
	seq = clean_sequence(seq)

	# Load classifier
	if os.path.exists(args.model):
		cls = KnownSpeciesClassifier.load_from_pickle(args.model)
	else:
		raise FileNotFoundError(args.model)

	res = cls.predict([seq])  # type: ignore
	label = res["labels"].tolist()[0]
	conf = float(res["confidence"][0])
	decision = label if conf >= args.unknown_threshold else "Unknown"

	# Build one-row DataFrame for taxonomy enrichment
	df = pd.DataFrame({
		"sequence": [seq],
		"predicted_species": [label],
		"confidence": [conf],
		"decision": [decision],
	})

	# Taxonomy CSV or default map
	tax_df = load_species_taxonomy(args.taxonomy)
	if tax_df is None and label in DEFAULT_TAXONOMY:
		tax_df = pd.DataFrame([DEFAULT_TAXONOMY[label]])
	df = enrich_records_with_taxonomy(df, tax_df)

	print(df.to_string(index=False))

	explanation = cls.explain_sequence(seq, top_n=10, top_k_classes=5) if args.explain else None
	if explanation is not None:
		print(
			f"\nMargin vs #2 ({explanation['second_best_species']}): "
			f"+{explanation['confidence_margin']:.4f}"
		)
		print("\nTop class probabilities:")
		print(pd.DataFrame(explanation["top_classes"]).to_string(index=False))
		if not explanation["feature_contributions"].empty:
			print("\nTop contributing k-mers in sequence:")
			print(explanation["feature_contributions"].to_string(index=False))

	if args.out_json:
		os.makedirs(os.path.dirname(args.out_json), exist_ok=True)
		record = df.to_dict(orient="records")[0]
		if explanation is not None:
			record["explainability"] = {
				"second_best_species": explanation["second_best_species"],
				"confidence_margin": explanation["confidence_margin"],
				"top_classes": explanation["top_classes"],
				"feature_contributions": explanation["feature_contributions"].to_dict(orient="records"),
			}
		with open(args.out_json, "w", encoding="utf-8") as f:
			json.dump(record, f, indent=2)
		print("Saved:", os.path.abspath(args.out_json))


if __name__ == "__main__":
	main()


