import os
import argparse
from typing import List

import pandas as pd
from Bio import SeqIO

from ai_edna_pipeline import (
	KnownSpeciesClassifier,
	clean_sequence,
	validate_sequence,
)


def stream_sequences_from_fastq(path: str, limit: int) -> List[str]:
	seqs: List[str] = []
	count = 0
	with open(path, "r", encoding="utf-8", errors="ignore") as handle:
		for rec in SeqIO.parse(handle, "fastq"):
			seq = clean_sequence(str(rec.seq))
			if validate_sequence(seq):
				seqs.append(seq)
				count += 1
				if limit > 0 and count >= limit:
					break
	return seqs


def main():
	parser = argparse.ArgumentParser(description="Pseudo-label high-confidence reads from FASTQ and retrain classifier")
	parser.add_argument("--fastq", required=True, help="Path to FASTQ file")
	parser.add_argument("--model", default=os.path.join(os.path.dirname(__file__), "..", "models", "edna_model.pkl"))
	parser.add_argument("--labeled_csv", default=os.path.join(os.path.dirname(__file__), "..", "models", "labeled_sequences_no_unknown.csv"))
	parser.add_argument("--out_pseudo", default=os.path.join(os.path.dirname(__file__), "..", "models", "pseudo_labeled.csv"))
	parser.add_argument("--limit", type=int, default=100000, help="Max reads to consider (0=all)")
	parser.add_argument("--batch", type=int, default=2000, help="Batch size for prediction")
	parser.add_argument("--threshold", type=float, default=0.98, help="Min confidence to accept pseudo-label")
	parser.add_argument("--max_per_class", type=int, default=25000, help="Cap accepted reads per predicted class")
	parser.add_argument("--retrain_out", default=os.path.join(os.path.dirname(__file__), "..", "models", "edna_model.pkl"))
	args = parser.parse_args()

	# Load model
	if not os.path.exists(args.model):
		raise FileNotFoundError(args.model)
	cls = KnownSpeciesClassifier.load_from_pickle(args.model)

	# Stream sequences
	seqs = stream_sequences_from_fastq(args.fastq, args.limit)
	print("Loaded sequences:", len(seqs))
	if not seqs:
		print("No valid sequences found.")
		return

	# Predict in batches
	preds, confs = [], []
	for i in range(0, len(seqs), args.batch):
		chunk = seqs[i:i + args.batch]
		res = cls.predict(chunk)  # type: ignore
		preds.extend(res["labels"].tolist())
		confs.extend([float(x) for x in res["confidence"]])
	print("Predicted batches:", (len(seqs) + args.batch - 1) // args.batch)

	# Select high-confidence
	rows = []
	class_counts = {}
	for s, y, c in zip(seqs, preds, confs):
		if c >= args.threshold:
			cnt = class_counts.get(y, 0)
			if cnt < args.max_per_class:
				rows.append({"sequence": s, "species": y})
				class_counts[y] = cnt + 1
	print("Accepted pseudo-labeled:", len(rows), "per-class caps:", class_counts)

	# Save pseudo-labeled CSV
	if rows:
		pd.DataFrame(rows).to_csv(args.out_pseudo, index=False)
		print("Saved pseudo labels to:", os.path.abspath(args.out_pseudo))
	else:
		print("No rows accepted; aborting retrain.")
		return

	# Merge with labeled and retrain
	labeled = pd.read_csv(args.labeled_csv) if os.path.exists(args.labeled_csv) else pd.DataFrame(columns=["sequence", "species"])
	merged = pd.concat([labeled, pd.DataFrame(rows)], ignore_index=True)
	merge_path = os.path.join(os.path.dirname(args.out_pseudo), "labeled_with_pseudo.csv")
	merged.to_csv(merge_path, index=False)
	print("Merged labeled size:", len(merged))

	# Call existing trainer
	from subprocess import run
	trainer = os.path.join(os.path.dirname(__file__), "train_known_classifier.py")
	cmd = [
		"python",
		trainer,
		"--csv", merge_path,
		"--out", args.retrain_out,
		"--feature", "kmer",
		"--k", "8",
		"--model", "rf",
	]
	print("Retraining:", " ".join(cmd))
	run(cmd, check=True)
	print("Retrained model saved to:", os.path.abspath(args.retrain_out))


if __name__ == "__main__":
	main()


