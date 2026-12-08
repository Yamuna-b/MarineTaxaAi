# MarineTaxaAi

**Live Dashboard:** https://marinetaxa-ai.streamlit.app/

An end-to-end environmental DNA (eDNA) species classification, novelty detection, and model explainability system built with **Python**, **scikit-learn**, **pandas**, **FastAPI**, **Streamlit**, **Pytest**, **Docker**, and **GitHub Actions**.

MarineTaxaAi classifies known marine and aquatic taxa from raw nucleotide sequences (`A/T/C/G`), flags low-confidence reads as candidate novel sequences, groups uncharacterized reads using unsupervised dimensionality reduction and density-based clustering, and surfaces both local and global model explanations alongside biodiversity metrics.

---

## Key Capabilities

- **eDNA Preprocessing & Feature Engineering:** Sanitizes raw sequences (`A/T/C/G`), parses `FASTQ` / `FASTA` (including `.gz` archives) via Biopython, and encodes reads into normalized `k`-mer frequency vectors (`k=8`, `65,536` features for the trained classifier).
- **Supervised Taxonomic Classification:** Classifies reads using a trained `scikit-learn` `RandomForestClassifier` ([models/edna_model.pkl](models/edna_model.pkl)) across 12 reference species, applying a configurable probability threshold (default `0.70`) to separate confident matches from `Unknown` / candidate novel reads.
- **Model Evaluation & Explainability:**
  - **Local (Per-Sequence) Attribution:** Displays top candidate class probabilities, confidence margin between the #1 and #2 predicted taxa, an interpretation summary, and the top contributing `8`-mer motifs actually present in the query read.
  - **Global Interpretability:** Extracts global Random Forest Gini feature importances (`feature_importances_`) across `8`-mer motifs with GC-ratio metadata.
  - **Cross-Validated Performance:** Computes stratified `K`-fold CV accuracy, macro F1, weighted F1, per-class precision/recall/F1 tables, an out-of-fold confusion matrix, and an automated confusion-matrix interpretation highlighting strongest taxa and frequent misclassifications.
- **Unsupervised Novelty Clustering & Biodiversity:** Projects sequence `k`-mer vectors into 2D cosine space with **UMAP**, clusters reads using **HDBSCAN** (with `DBSCAN` fallback) + outlier/k-NN novelty scoring, and computes Species Richness, Shannon Diversity ($H'$), Simpson Diversity ($1-D$), and Evenness.
- **Dual Interfaces:** Interactive **Streamlit Dashboard** ([app.py](app.py)) with User/Research modes for single-sequence & batch eDNA exploration, alongside a lightweight **FastAPI REST Service** ([api/app.py](api/app.py)) and CLI scripts for programmatic inference, evaluation, and explainability.

---

## System Architecture & Diagrams

### 1. High-Level System Overview

```mermaid
flowchart LR
    UI["Streamlit Workbench (app.py)"] --> CORE["Core ML Pipeline (scripts/ai_edna_pipeline.py)"]
    API["FastAPI Service (api/app.py)"] --> CORE
    CLI["CLI Scripts (train / predict_single / predict_fastq)"] --> CORE

    CORE --> MODEL["Trained Classifier (models/edna_model.pkl)"]
    CORE --> DATA["Reference Corpus (models/labeled_sequences_no_unknown.csv)"]
    CORE --> TAX["Taxonomy Map (species_taxonomy.csv)"]

    CI["GitHub Actions (.github/workflows/ci.yml)"] --> TEST["Pytest Suite (tests/)"]
    CI --> DOCKER["Docker Builds (Dockerfile & Dockerfile.api)"]
```

### 2. ML Training, Cross-Validation & Explainability Pipeline

```mermaid
flowchart TD
    CSV["Labeled Dataset (sequence, species)"] --> CLEAN["clean_sequence() (A/T/C/G filter)"]
    CLEAN --> KMERS["k-mer Frequency Vectorizer (k=8, 65,536 dims)"]

    KMERS --> TRAIN["Train RandomForestClassifier + LabelEncoder"]
    TRAIN --> PKL["Serialize Model (models/edna_model.pkl)"]
    TRAIN --> GIMP["Global Gini Feature Importance (Top 8-mers)"]

    KMERS --> FILTER["Filter Classes with >= cv_folds Samples"]
    FILTER --> CV["Stratified K-Fold Cross-Validation"]
    CV --> METRICS["Accuracy, Macro F1, Weighted F1, Per-Class Report"]
    CV --> CM["Out-of-Fold Confusion Matrix + Automated Interpretation"]
```

### 3. Single-Sequence Inference & Local Explainability Flow

```mermaid
sequenceDiagram
    actor User
    participant Client as Pipeline / CLI / API
    participant Pipeline as KnownSpeciesClassifier
    participant Tax as Taxonomy Lookup

    User->>Client: Submit DNA sequence + confidence_threshold
    Client->>Pipeline: clean_sequence() & kmer_frequency_vector(k=8)
    Pipeline->>Pipeline: RandomForest predict_proba() over 12 taxa
    Pipeline->>Pipeline: explain_sequence() -> margin (#1 vs #2) & active k-mer attributions
    alt confidence >= threshold
        Pipeline-->>Client: Known Species Match + confidence + top k-mers
    else confidence < threshold
        Pipeline-->>Client: Candidate Novel / Unknown + closest reference
    end
    Client->>Tax: Enrich predicted taxon (Domain -> Species)
    Tax-->>User: Prediction, probability breakdown, k-mer attributions & lineage
```

### 4. Batch FASTQ Analysis, Novelty Clustering & Biodiversity Flow

```mermaid
flowchart TD
    IN["FASTQ / FASTA Input"] --> PARSE["Biopython SeqIO Parse & Length Filter (>= 50 bp)"]
    PARSE --> SUP["Supervised Classifier (edna_model.pkl, k=8)"]
    PARSE --> UNSUP["Unsupervised Vectorizer (k-mer vectors)"]

    SUP --> THRESH["Apply Confidence Threshold (Known vs Unknown)"]
    THRESH --> ABUND["Species Abundance Counts & Relative Proportions"]
    THRESH --> BIO["Biodiversity Indices (Richness, Shannon H', Simpson 1-D, Evenness)"]

    UNSUP --> UMAP["UMAP 2D Projection (cosine metric)"]
    UMAP --> CLUST["HDBSCAN Clustering (DBSCAN fallback)"]
    CLUST --> NOV["Outlier / k-NN Novelty Scoring"]

    ABUND --> OUT["Interactive Plots & CSV/JSON Exports"]
    BIO --> OUT
    NOV --> OUT
```

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Language & Runtime** | Python 3.12 |
| **ML & Data Processing** | `scikit-learn==1.7.2`, `pandas`, `numpy`, `scipy` |
| **Genomics & Clustering** | `biopython`, `umap-learn`, `hdbscan` |
| **Interactive UI** | `streamlit`, `plotly` |
| **REST API** | `fastapi`, `uvicorn`, `pydantic`, `python-dotenv` |
| **Testing & CI/CD** | `pytest`, GitHub Actions (`.github/workflows/ci.yml`) |
| **Containerization** | Docker (`Dockerfile`, `Dockerfile.api`) |

---

## Project Structure

```text
MarineTaxaAi/
├── .github/
│   └── workflows/ci.yml                  # CI pipeline: py_compile, pytest, Docker builds
├── .streamlit/
│   └── config.toml                       # Streamlit dark theme & upload settings
├── api/
│   ├── app.py                            # FastAPI service (/health, /ready, /predict, /docs)
│   └── requirements.txt                  # Minimal API-only dependencies
├── data/
│   └── SRR12076396_1.fastq               # Sample marine FASTQ reads for quick testing
├── models/
│   ├── edna_model.pkl                    # Trained RandomForestClassifier (k=8, 12 taxa)
│   ├── labeled_sequences.csv             # Full labeled corpus (254 sequences, 19 labels)
│   └── labeled_sequences_no_unknown.csv  # Known-species corpus (171 sequences, 12 taxa)
├── scripts/
│   ├── ai_edna_pipeline.py               # Core preprocessing, training, evaluation & explainability
│   ├── train_known_classifier.py         # CLI model training & stratified CV evaluation
│   ├── predict_single.py                 # CLI single-sequence prediction with taxonomy
│   ├── predict_fastq.py                  # CLI batch FASTQ analysis & JSON/CSV export
│   └── pseudo_label_from_fastq.py        # High-confidence pseudo-labeling training helper
├── tests/
│   ├── test_api.py                       # FastAPI endpoint & validation tests (Pytest)
│   └── test_pipeline.py                  # Pipeline, CV evaluation & explainability tests (Pytest)
├── app.py                                # Streamlit workbench application
├── species_taxonomy.csv                  # Taxonomic hierarchy table (Domain -> Species)
├── Dockerfile                            # Container image for Streamlit workbench (port 8501)
├── Dockerfile.api                        # Container image for FastAPI service (port 8080)
├── DEPLOYMENT.md                         # Cloud & container deployment instructions
└── requirements.txt                      # Full workbench & testing dependencies
```

---

## Getting Started

Requires **Python 3.12** (see [.python-version](.python-version)).

```bash
git clone https://github.com/Yamuna-b/MarineTaxaAi.git
cd MarineTaxaAi

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 1. Launch the Streamlit Dashboard

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser to explore:
- **Deep-Sea Analysis:** Single-sequence DNA classification, User/Research mode toggle, sample sequence presets, taxonomic lineage lookup, and batch FASTQ/FASTA upload with biodiversity metrics and UMAP/HDBSCAN plots.
- **Novel Taxa Discovery & Bathymetry Explorer:** Clustering threshold controls, bathymetric sampling maps, and depth-profile charts.
- **AI Pipeline, Database, Expert Review & Research Hub:** Workflow configuration, reference dataset explorer, and collaborative review views.

### 2. Run the FastAPI Inference Service

```bash
python -m uvicorn api.app:app --host 0.0.0.0 --port 8080
```

Interactive Swagger docs are served at `http://localhost:8080/docs`.

**Endpoints:**
- `GET /health` — Process liveness check.
- `GET /ready` — Verifies the serialized model is loaded (`503` if unavailable).
- `GET /config` — Active runtime configuration summary.
- `POST /predict` — Classifies a DNA sequence with confidence thresholding.

Example request:

```bash
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{"sequence":"GCTCCACGCCAGCGAGCCGGGCTTCTTACCCATTTAAAGTTTGAGAATAGGTTGAGATCGTTTCGGCCCCAAGACCTCTAATCATTCGCTTTACCGGATAAAACTGCGTGGCGGGGGTGCGTCGGGTCTGCGAGAGCGCCAGCTATCCTGA","confidence_threshold":0.7}'
```

### 3. CLI Training, Evaluation & Prediction

**Train and evaluate with stratified cross-validation:**

```bash
python scripts/train_known_classifier.py \
  --csv models/labeled_sequences_no_unknown.csv \
  --k 8 \
  --model rf \
  --eval \
  --cv 3
```

**Predict a single sequence with k-mer explainability:**

```bash
python scripts/predict_single.py \
  --seq "GCTCCACGCCAGCGAGCCGGGCTTCTTACCCATTTAAAGTTTGAGAATAGGTTGAGATCGTTTCGGCCCCAAGACCTCTAATCATTCGCTTTACCGGATAAAACTGCGTGGCGGGGGTGCGTCGGGTCTGCGAGAGCGCCAGCTATCCTGA" \
  --unknown_threshold 0.7 \
  --explain
```

**Analyze a batch FASTQ file:**

```bash
python scripts/predict_fastq.py \
  --fastq data/SRR12076396_1.fastq \
  --limit 100 \
  --out_csv results/predictions.csv \
  --out_json results/predictions.json
```

---

## Testing & Continuous Integration

Run the full Pytest suite locally:

```bash
pytest -v
```

The test suite covers:
- **API tests ([tests/test_api.py](tests/test_api.py)):** Real model readiness & prediction, `503` behavior when the model is unavailable, and input validation (`400` / `422`).
- **Pipeline tests ([tests/test_pipeline.py](tests/test_pipeline.py)):** Sequence cleaning, `k`-mer frequency normalization, biodiversity indices, local & global Random Forest explainability, and stratified cross-validated evaluation.

GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) automatically runs syntax checks (`py_compile`), `pytest -v`, and Docker image builds (`Dockerfile.api` and `Dockerfile`) on every push and pull request to `main`.

---

## Docker Usage

**Run the Streamlit Workbench container:**

```bash
docker build -t marinetaxa-app .
docker run --rm -p 8501:8501 marinetaxa-app
```

**Run the lightweight FastAPI container:**

```bash
docker build -f Dockerfile.api -t marinetaxa-api .
docker run --rm -p 8080:8080 marinetaxa-api
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for hosting instructions (Streamlit Community Cloud, Docker hosts, and API-only setups).

---

## Data & Scope Notes

- The checked-in reference dataset ([models/labeled_sequences_no_unknown.csv](models/labeled_sequences_no_unknown.csv)) contains 171 sequences across 12 known species (`scikit-learn==1.7.2`). Ultra-rare classes with fewer samples than the selected CV fold count (such as `Danio_rerio` with 2 rows and `Pseudomonas_aeruginosa` with 1 row in 3-fold CV) are automatically excluded from stratified fold scoring and reported transparently in evaluation outputs.
- Confidence thresholding and UMAP/HDBSCAN outlier scores are intended as analytical triage signals for candidate novel taxa rather than standalone taxonomic confirmation.
