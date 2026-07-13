# Marine Taxa AI – AI‑Driven eDNA Species Classification System

## Overview

Marine Taxa AI is a **placement‑project‑ready** solution that provides an end‑to‑end pipeline for environmental DNA (eDNA) analysis. It combines state‑of‑the‑art machine‑learning models with interactive Streamlit dashboards to detect both **known** and **novel** marine species from raw DNA sequencing data. The system is designed for easy deployment, reproducibility, and extensibility, making it an ideal showcase for data‑science and bioinformatics roles.

## Workflow

1. **Data Preparation**
   - **Input:**
     - Labeled DNA sequences in CSV format (`labeled_sequences.csv`).
     - Raw sequencing reads in FASTQ format.
   - **Pre‑processing:** Quality filtering, length trimming, and removal of adapters.

2. **Feature Extraction**
   - **K‑mer Counting:** Converts sequences into k‑mer frequency vectors (default `k=6`).
   - **Additional Features:** GC‑content, base‑composition, and optional physicochemical descriptors.

3. **Model Training**
   - **Algorithm:** Random Forest Classifier (scikit‑learn) trained on k‑mer features.
   - **Label Encoding:** Species names are transformed into numeric labels.
   - **Output:** Serialized model saved as `models/edna_model.pkl`.

4. **Prediction & Novelty Detection**
   - **Known Species Prediction:** Returns the most probable species and a confidence score.
   - **Thresholding:** Sequences with confidence < `0.6` (default) are marked **"Unknown"**.
   - **Novel Species Discovery:** Unassigned sequences are clustered with DBSCAN; clusters are scored for novelty based on pairwise distances.

5. **Biodiversity Metrics**
   - Species richness, Shannon & Simpson diversity indices, and evenness calculations are generated automatically.

6. **Visualization**
   - Interactive dashboards (Streamlit) display:
     - Species abundance bar plots.
     - Confidence‑score histograms.
     - GC‑content vs. novelty‑score scatter plots.
     - Cluster‑size distributions.

## File / Directory Structure

```
MarineTaxaAI/
├─ app.py                     # Legacy entry point (optional)
├─ requirements.txt           # Python dependencies
├─ runtime.txt                # Python runtime version (e.g., python-3.11)
├─ netlify.toml               # Netlify deployment config (if used)
├─ models/                    # Trained model files & label encoder
│   └─ edna_model.pkl
├─ data/                      # Raw FASTQ and CSV inputs
│   ├─ raw_fastq/
│   └─ labeled_sequences.csv
├─ results/                   # Prediction outputs & metrics
├─ scripts/                   # Core pipeline scripts
│   ├─ train_known_classifier.py
│   ├─ integrated_edna_dashboard.py
│   ├─ predict_new.py
│   └─ utils.py
└─ README.md                  # This documentation
```

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/MarineTaxaAI.git
cd MarineTaxaAI

# Create a virtual environment (Windows)
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

> **Note:** The project targets **Python 3.11** (see `runtime.txt`). Adjust the runtime if your environment differs.

## Usage

1. **Train the model** (run once or after adding new labeled data):
   ```bash
   python scripts/train_known_classifier.py
   ```
2. **Launch the interactive dashboard**:
   ```bash
   streamlit run scripts/integrated_edna_dashboard.py
   ```
   - Upload FASTQ files or paste individual sequences.
   - Adjust k‑mer length and confidence thresholds in the sidebar.
3. **Predict on a new FASTQ file via CLI** (optional):
   ```bash
   python scripts/predict_new.py --input path/to/sample.fastq
   ```
   - Outputs predictions to `results/`.

## Configuration

- **`config.yaml`** (optional) – Override default parameters:
  ```yaml
  k_mer: 6
  confidence_threshold: 0.6
  dbscan_eps: 0.5
  dbscan_min_samples: 5
  ```
- Version: **v1.0.0** (first stable release).

## References & Helpful Links

- Scikit‑learn documentation: https://scikit-learn.org/
- Streamlit documentation: https://streamlit.io/
- DBSCAN algorithm details: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html

---

For questions, contributions, or to report issues, please open an issue or a pull request on the GitHub repository.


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