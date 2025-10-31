# AI-Driven eDNA Species Classification System

## Overview
This project provides an integrated pipeline for environmental DNA (eDNA) analysis, enabling both known and novel species detection from DNA sequence data. The system includes:
- Training and prediction scripts
- Streamlit dashboards for interactive analysis
- Support for batch (FASTQ) and single-sequence classification
- Biodiversity metrics and visualizations

## Workflow

### 1. Data Preparation
- **Input:** Labeled DNA sequences in CSV format (`labeled_sequences.csv`), and raw sequence data in FASTQ format.
- **Preprocessing:** Sequences are cleaned and filtered for quality and length.

### 2. Feature Extraction
- **K-mer Counting:** Sequences are converted into k-mer frequency vectors (default k=6 or 7).
- **Additional Features:** GC content and base composition are also used.

### 3. Model Training
- **Algorithm:**
	- **Random Forest Classifier** (scikit-learn): Trained on k-mer features to predict known species.
	- **Label Encoding:** Species names are encoded for classification.
- **Output:** Trained model is saved as `edna_model.pkl`.

### 4. Prediction & Novelty Detection
- **Known Species Prediction:**
	- For each input sequence, the model predicts the most likely species and outputs a confidence score (probability).
	- If the confidence is below a user-defined threshold, the sequence is labeled as "Unknown".
- **Novel Species Discovery:**
	- **DBSCAN Clustering:** Unassigned/unknown sequences are clustered in feature space to discover potential novel species groups.
	- **Novelty Score:** Calculated using pairwise distances in feature space.

### 5. Biodiversity Metrics
- **Species Richness:** Number of unique species detected.
- **Shannon Diversity Index:** Measures diversity considering both abundance and evenness.
- **Simpson Diversity Index:** Probability that two individuals randomly selected belong to different species.
- **Evenness:** How evenly individuals are distributed across species.

### 6. Visualization
- **Species Abundance Bar Plots**
- **Confidence Score Histograms**
- **GC Content vs. Novelty Score Scatter Plots**
- **Cluster Size Distributions**

## Main Scripts
- `train_known_classifier.py`: Trains the Random Forest classifier on labeled data.
- `interactive_species_classifier.py`: Streamlit app for interactive batch analysis and visualization.
- `integrated_edna_dashboard.py`: Advanced dashboard with batch and single-sequence tabs, taxonomy enrichment, and more settings.
- `ai_edna_pipeline.py`: Core pipeline functions for feature extraction, prediction, clustering, and metrics.

## Algorithms Used
- **Random Forest Classifier:** For supervised species prediction.
- **DBSCAN:** For unsupervised clustering of novel/unknown sequences.
- **LabelEncoder:** For encoding species labels.
- **Pairwise Distances:** For novelty scoring.
- **Biodiversity Indices:** Shannon, Simpson, and evenness calculations using pandas/numpy.

## Usage
1. **Install dependencies:**
	 ```bash
	 pip install -r requirements.txt
	 ```
2. **Train the model:**
	 ```bash
	 python scripts/train_known_classifier.py
	 ```
3. **Run the dashboard:**
	 ```bash
	 streamlit run scripts/integrated_edna_dashboard.py
	 ```
4. **Upload FASTQ or paste sequences in the dashboard to analyze.**

## File Structure
- `models/`: Trained model and labeled data
- `data/`: Raw sequence data
- `results/`: Output predictions and metrics
- `scripts/`: All pipeline and dashboard scripts

## Customization
- **Thresholds and k-mer length** can be adjusted in the dashboard sidebar.
- **Model and labeled data paths** are configurable.

## References
- scikit-learn documentation: https://scikit-learn.org/
- Streamlit documentation: https://docs.streamlit.io/
- DBSCAN clustering: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html

---
For questions or contributions, please open an issue or pull request.
# AI_Driven_EDNA_Analysis