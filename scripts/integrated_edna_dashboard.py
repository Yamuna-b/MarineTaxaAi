import os
import io
import pickle

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

from ai_edna_pipeline import (
    full_analysis_from_fastq_bytes,
    KnownSpeciesClassifier,
    clean_sequence,
    load_species_taxonomy,
    enrich_records_with_taxonomy,
    DEFAULT_TAXONOMY,
)


st.set_page_config(page_title="AI-Driven eDNA Pipeline", layout="wide")
st.title("🧬 AI-Driven eDNA Analysis: Known + Novel + Biodiversity")

st.markdown("Upload a FASTQ file for batch analysis, or switch to the Single Sequence tab to classify one sequence with taxonomy.")

# Resolve default model/csv paths relative to this script location
BASE_DIR = os.path.dirname(__file__)
DEFAULT_MODEL = os.path.normpath(os.path.join(BASE_DIR, "..", "models", "edna_model.pkl"))
DEFAULT_LABELED = os.path.normpath(os.path.join(BASE_DIR, "..", "models", "labeled_sequences.csv"))

with st.sidebar:
	st.header("Settings")
	unknown_threshold = st.slider("Known classification threshold", 0.0, 1.0, 0.7, 0.01)
	k = st.selectbox("k-mer length", [4, 5, 6, 7], index=2)
	classifier_pickle = st.text_input("Optional classifier pickle path", DEFAULT_MODEL)
	labeled_csv = st.text_input("Optional labeled CSV (sequence,label)", DEFAULT_LABELED)

	model_exists = os.path.exists(classifier_pickle)
	csv_exists = os.path.exists(labeled_csv)
	st.caption(f"Model file found: {'Yes' if model_exists else 'No'}")
st.caption(f"Labeled CSV found: {'Yes' if csv_exists else 'No'}")


tab_batch, tab_single = st.tabs(["Batch FASTQ", "Single Sequence"])

with tab_batch:
    uploaded = st.file_uploader("Upload FASTQ", type=["fastq", "fq"], key="fastq_upl")
    if uploaded is not None:
        bytes_data = uploaded.getvalue()
        with st.spinner("Running analysis..."):
            results = full_analysis_from_fastq_bytes(
                bytes_data,
                classifier_pickle_path=classifier_pickle if os.path.exists(classifier_pickle) else None,
                labeled_csv_path=labeled_csv if os.path.exists(labeled_csv) else None,
                unknown_threshold=unknown_threshold,
                k=k,
            )

            records = results["records"]
            abundance = results["abundance"]
            biodiv = results["biodiversity"]
            embed = results["embedding"]

        st.subheader("Known species predictions and novelty signals")
        st.dataframe(records, use_container_width=True)

        st.subheader("Abundance estimates")
        st.dataframe(abundance, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Species Richness", biodiv.get("Species Richness", 0))
        with col2:
            st.metric("Shannon Diversity", biodiv.get("Shannon Diversity", 0.0))
        with col3:
            st.metric("Simpson Diversity", biodiv.get("Simpson Diversity", 0.0))

        st.subheader("Visualizations")
        # Abundance bar plot
        fig1, ax1 = plt.subplots()
        if not abundance.empty:
            abundance.plot.bar(x="species", y="count", ax=ax1, color="teal")
            ax1.set_title("Species Abundance (counts)")
            ax1.set_xlabel("Species")
            ax1.set_ylabel("Count")
        st.pyplot(fig1)

        # Confidence histogram
        fig2, ax2 = plt.subplots()
        if not records.empty:
            sns.histplot(records["confidence"], bins=20, ax=ax2, color="orange")
            ax2.set_title("Confidence distribution")
        st.pyplot(fig2)

        # UMAP embedding scatter
        if embed is not None and len(embed) > 0:
            fig3, ax3 = plt.subplots()
            df_plot = pd.DataFrame(embed, columns=["x", "y"])
            df_plot["cluster"] = records["cluster"].values if "cluster" in records.columns else -1
            sns.scatterplot(data=df_plot, x="x", y="y", hue="cluster", palette="tab10", ax=ax3, s=20)
            ax3.set_title("UMAP + HDBSCAN clusters")
            st.pyplot(fig3)

        # GC vs outlier score
        if "outlier_score" in records.columns:
            fig4, ax4 = plt.subplots()
            gc = records["sequence"].apply(lambda s: (s.count("G") + s.count("C")) / len(s) if len(s) else 0.0)
            sns.scatterplot(x=gc, y=records["outlier_score"], hue=records["cluster"], ax=ax4, palette="viridis", s=20)
            ax4.set_xlabel("GC content")
            ax4.set_ylabel("Outlier score")
            ax4.set_title("Outlier score vs GC content")
            st.pyplot(fig4)
    else:
        st.info("Upload a FASTQ file to begin.")

with tab_single:
    st.write("Classify a single sequence or upload the first record from FASTQ/FASTA.")
    colx, coly = st.columns(2)
    with colx:
        input_mode = st.radio("Input type", ["Paste sequence", "Upload FASTQ", "Upload FASTA"], horizontal=True, key="single_mode")
    seq = ""
    if input_mode == "Paste sequence":
        seq = st.text_area("Sequence (A/T/C/G)", height=120)
    elif input_mode == "Upload FASTQ":
        upl = st.file_uploader("FASTQ file", type=["fastq", "fq"], key="single_fastq")
        if upl is not None:
            from Bio import SeqIO
            stream = io.StringIO(upl.getvalue().decode("utf-8", errors="ignore"))
            for rec in SeqIO.parse(stream, "fastq"):
                seq = str(rec.seq)
                break
    else:
        upl = st.file_uploader("FASTA file", type=["fasta", "fa", "fna"], key="single_fasta")
        if upl is not None:
            from Bio import SeqIO
            stream = io.StringIO(upl.getvalue().decode("utf-8", errors="ignore"))
            for rec in SeqIO.parse(stream, "fasta"):
                seq = str(rec.seq)
                break

    if st.button("Predict single", type="primary", key="predict_single_btn"):
        if not os.path.exists(classifier_pickle):
            st.error(f"Model not found: {classifier_pickle}")
        else:
            seq_clean = clean_sequence(seq)
            if not seq_clean:
                st.warning("Please provide a valid sequence.")
            else:
                with st.spinner("Predicting..."):
                    cls = KnownSpeciesClassifier.load_from_pickle(classifier_pickle)
                    res = cls.predict([seq_clean])  # type: ignore
                    label = res["labels"].tolist()[0]
                    conf = float(res["confidence"][0])
                    decision = label if conf >= unknown_threshold else "Unknown"
                    out = pd.DataFrame({
                        "sequence": [seq_clean],
                        "predicted_species": [label],
                        "confidence": [conf],
                        "decision": [decision],
                    })
                    tax_df = load_species_taxonomy(None)
                    if label in DEFAULT_TAXONOMY:
                        tax_df = pd.DataFrame([DEFAULT_TAXONOMY[label]])
                    out = enrich_records_with_taxonomy(out, tax_df)
                    st.dataframe(out, use_container_width=True)


