import os
import json
import argparse
from ai_edna_pipeline import (
	KnownSpeciesClassifier,
	evaluate_classifier_dataset,
	train_and_save_known_classifier,
)


def main():
	parser = argparse.ArgumentParser(description="Train and evaluate known-species classifier from labeled CSV")
	parser.add_argument("--csv", required=True, help="Path to labeled_sequences.csv (columns: sequence,label)")
	parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "models", "edna_model.pkl"), help="Output pickle path")
	parser.add_argument("--feature", choices=["kmer", "legacy"], default="kmer", help="Feature mode")
	parser.add_argument("--k", type=int, default=8, help="k for k-mer features")
	parser.add_argument("--model", choices=["logreg", "rf"], default="rf", help="Classifier type")
	parser.add_argument("--eval", action="store_true", help="Run stratified cross-validation evaluation and print report")
	parser.add_argument("--cv", type=int, default=3, help="Number of stratified CV folds when --eval is set")
	parser.add_argument("--report_json", default=None, help="Optional path to save evaluation & feature importance JSON")
	args = parser.parse_args()

	out = train_and_save_known_classifier(
		csv_path=args.csv,
		output_pickle=args.out,
		feature_mode=args.feature,
		k=args.k,
		model_type=args.model,
	)
	print(f"Saved classifier to: {out}")

	if args.eval or args.report_json:
		metrics = evaluate_classifier_dataset(
			csv_path=args.csv,
			feature_mode=args.feature,
			k=args.k,
			model_type=args.model,
			cv_folds=args.cv,
		)
		cls = KnownSpeciesClassifier.load_from_pickle(out)
		top_feats = cls.get_global_feature_importance(top_n=15) if cls else None

		print(
			f"CV ({metrics['cv_folds']}-fold, n={metrics['evaluated_rows']}): "
			f"accuracy={metrics['accuracy']:.4f}, macro_f1={metrics['macro_f1']:.4f}, weighted_f1={metrics['weighted_f1']:.4f}"
		)
		if metrics["excluded_classes"]:
			print(f"Excluded rare classes (<{metrics['cv_folds']} samples): {metrics['excluded_classes']}")
		print("\nPer-class report:")
		print(metrics["per_class_report"].to_string(index=False))
		if top_feats is not None and not top_feats.empty:
			print("\nTop discriminative features:")
			print(top_feats.head(10).to_string(index=False))

		if args.report_json:
			os.makedirs(os.path.dirname(os.path.abspath(args.report_json)), exist_ok=True)
			payload = {
				"accuracy": metrics["accuracy"],
				"macro_f1": metrics["macro_f1"],
				"weighted_f1": metrics["weighted_f1"],
				"cv_folds": metrics["cv_folds"],
				"evaluated_rows": metrics["evaluated_rows"],
				"unique_sequences": metrics["unique_sequences"],
				"excluded_classes": metrics["excluded_classes"],
				"per_class_report": metrics["per_class_report"].to_dict(orient="records"),
				"confusion_matrix": metrics["confusion_matrix"].to_dict(),
				"top_features": top_feats.to_dict(orient="records") if top_feats is not None else [],
			}
			with open(args.report_json, "w", encoding="utf-8") as f:
				json.dump(payload, f, indent=2)
			print(f"Saved evaluation report to: {os.path.abspath(args.report_json)}")


if __name__ == "__main__":
	main()


