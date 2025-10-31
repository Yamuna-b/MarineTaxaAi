import os
import argparse
from ai_edna_pipeline import train_and_save_known_classifier


def main():
	parser = argparse.ArgumentParser(description="Train known-species classifier from labeled CSV")
	parser.add_argument("--csv", required=True, help="Path to labeled_sequences.csv (columns: sequence,label)")
	parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "models", "edna_model.pkl"), help="Output pickle path")
	parser.add_argument("--feature", choices=["kmer", "legacy"], default="kmer", help="Feature mode")
	parser.add_argument("--k", type=int, default=6, help="k for k-mer features")
	parser.add_argument("--model", choices=["logreg", "rf"], default="logreg", help="Classifier type")
	args = parser.parse_args()

	out = train_and_save_known_classifier(
		csv_path=args.csv,
		output_pickle=args.out,
		feature_mode=args.feature,
		k=args.k,
		model_type=args.model,
	)
	print(f"Saved classifier to: {out}")


if __name__ == "__main__":
	main()


