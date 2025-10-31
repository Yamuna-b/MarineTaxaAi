import os
import io
import pandas as pd
import streamlit as st

from ai_edna_pipeline import (
	KnownSpeciesClassifier,
	clean_sequence,
	load_species_taxonomy,
	enrich_records_with_taxonomy,
	DEFAULT_TAXONOMY,
)


def read_first_fastq_bytes(file_bytes: bytes) -> str:
	from Bio import SeqIO
	stream = io.StringIO(file_bytes.decode("utf-8", errors="ignore"))
	for rec in SeqIO.parse(stream, "fastq"):
		return clean_sequence(str(rec.seq))
	return ""


def read_first_fasta_bytes(file_bytes: bytes) -> str:
	from Bio import SeqIO
	stream = io.StringIO(file_bytes.decode("utf-8", errors="ignore"))
	for rec in SeqIO.parse(stream, "fasta"):
		return clean_sequence(str(rec.seq))
	return ""


def predict_single(seq: str, model_path: str, threshold: float, taxonomy_csv: str | None) -> pd.DataFrame:
	seq = clean_sequence(seq)
	cls = KnownSpeciesClassifier.load_from_pickle(model_path)
	res = cls.predict([seq])  # type: ignore
	label = res["labels"].tolist()[0]
	conf = float(res["confidence"][0])
	decision = label if conf >= threshold else "Unknown"
	df = pd.DataFrame({
		"sequence": [seq],
		"predicted_species": [label],
		"confidence": [conf],
		"decision": [decision],
	})
	# taxonomy
	tax_df = load_species_taxonomy(taxonomy_csv)
	if tax_df is None and label in DEFAULT_TAXONOMY:
		tax_df = pd.DataFrame([DEFAULT_TAXONOMY[label]])
	return enrich_records_with_taxonomy(df, tax_df)


def main():
	st.set_page_config(page_title="Single Sequence Classifier", page_icon="🧬", layout="centered")
	st.title("🧬 Single Sequence eDNA Classifier")
	st.caption("Upload a single sequence or paste it below. The app predicts species and attaches taxonomy.")

	col1, col2 = st.columns(2)
	with col1:
		model_path = st.text_input("Model path", os.path.join(os.path.dirname(__file__), "..", "models", "edna_model.pkl"))
	with col2:
		threshold = st.slider("Unknown threshold", 0.0, 1.0, 0.7, 0.01)

	use_tax = st.toggle("Use taxonomy CSV (optional)", value=False)
	tax_path = None
	if use_tax:
		ax = st.text_input("Taxonomy CSV path", os.path.join(os.path.dirname(__file__), "..", "species_taxonomy.csv"))
		if ax:
			tax_path = ax

	input_mode = st.radio("Input type", ["Paste sequence", "Upload FASTQ", "Upload FASTA"], horizontal=True)

	seq = ""
	if input_mode == "Paste sequence":
		seq = st.text_area("Sequence (A/T/C/G)", height=120)
	elif input_mode == "Upload FASTQ":
		upl = st.file_uploader("FASTQ file", type=["fastq", "fq", "txt"])
		if upl is not None:
			seq = read_first_fastq_bytes(upl.getvalue())
	elif input_mode == "Upload FASTA":
		upl = st.file_uploader("FASTA file", type=["fasta", "fa", "fna", "txt"])
		if upl is not None:
			seq = read_first_fasta_bytes(upl.getvalue())

	if st.button("Predict", type="primary"):
		if not os.path.exists(model_path):
			st.error(f"Model not found: {model_path}")
			return
		if not seq:
			st.warning("Please provide a valid sequence or upload a file with at least one record.")
			return
		with st.spinner("Predicting..."):
			try:
				res_df = predict_single(seq, model_path, threshold, tax_path)
				st.subheader("Result")
				st.dataframe(res_df, use_container_width=True)
				st.download_button("Download JSON", res_df.to_json(orient="records", indent=2), file_name="single_prediction.json", mime="application/json")
			except Exception as e:
				st.exception(e)


if __name__ == "__main__":
	main()


