import os
import pandas as pd


def main() -> None:
	p_in = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "models", "labeled_sequences.csv"))
	p_out = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "models", "labeled_sequences_no_unknown.csv"))
	df = pd.read_csv(p_in)
	labcol = "species" if "species" in df.columns else "label"
	mask = ~df[labcol].astype(str).str.match(r"^Unknown(_\d+)?$", na=False)
	df2 = df[mask]
	df2.to_csv(p_out, index=False)
	print("Saved:", os.path.abspath(p_out), "rows:", len(df2))


if __name__ == "__main__":
	main()


