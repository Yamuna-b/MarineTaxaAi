# ai_edna_pipeline.py – Detailed Module README

## Purpose
This module provides the core pipeline for environmental DNA (eDNA) analysis, including:
- Sequence cleaning and validation
- Feature extraction (k-mer and legacy features)
- Supervised species classification
- Unsupervised novelty detection
- Biodiversity metrics
- Taxonomy enrichment
- Batch analysis from FASTQ files

## Key Components

### 1. Sequence Handling
- **clean_sequence(seq):** Cleans and uppercases DNA sequences, removing non-ATCG characters.
- **validate_sequence(seq, min_len):** Checks if a sequence is valid and meets minimum length.
- **parse_fastq_bytes(file_bytes):** Parses FASTQ bytes into (id, sequence) tuples.

### 2. Feature Extraction
- **kmer_frequency_vector(seq, k):** Converts a sequence into a normalized k-mer frequency vector.
- **batch_kmer_vectors(seqs, k):** Batch version for multiple sequences.
- **legacy_gc_base_features(seq):** Extracts GC content and base composition (A/T/C/G ratios).

### 3. Supervised Classification
- **KnownSpeciesClassifier:**
  - Loads/saves models (pickle)
  - Trains on labeled CSVs (Logistic Regression or Random Forest)
  - Predicts species and confidence for new sequences
  - Supports both k-mer and legacy feature modes

### 4. Unsupervised Novelty Detection
- **UnsupervisedNoveltyDetector:**
  - Uses UMAP for dimensionality reduction
  - Clusters with HDBSCAN (if available) or DBSCAN fallback
  - Computes outlier/novelty scores for each sequence

### 5. Biodiversity & Abundance
- **compute_biodiversity_metrics:** Calculates richness, Shannon, Simpson, and evenness indices.
- **estimate_abundance:** Computes species counts and relative abundances.

### 6. Taxonomy Enrichment
- **load_species_taxonomy:** Loads taxonomy CSVs and normalizes columns.
- **enrich_records_with_taxonomy:** Joins taxonomy info to prediction results.

### 7. Batch Analysis
- **full_analysis_from_fastq_bytes:**
  - End-to-end analysis pipeline for a FASTQ file
  - Cleans, validates, extracts features, predicts, clusters, computes metrics, and enriches with taxonomy
  - Returns a dictionary with records, embedding, abundance, and biodiversity

## Algorithms Used
- **Logistic Regression / Random Forest:** For supervised species prediction
- **UMAP:** For embedding sequences in 2D space
- **HDBSCAN/DBSCAN:** For clustering and novelty detection
- **LabelEncoder:** For encoding species labels
- **Pairwise Distances:** For novelty scoring and kNN fallback

## Usage Example
```python
from ai_edna_pipeline import full_analysis_from_fastq_bytes

with open('data/my_sequences.fastq', 'rb') as f:
    fastq_bytes = f.read()

results = full_analysis_from_fastq_bytes(
    fastq_bytes,
    classifier_pickle_path='models/edna_model.pkl',
    labeled_csv_path='models/labeled_sequences.csv',
    unknown_threshold=0.7,
    k=6
)

records_df = results['records']
print(records_df.head())
```

## Customization
- **Feature mode:** Choose between k-mer and legacy features
- **Model type:** Logistic Regression (default) or Random Forest
- **Clustering:** HDBSCAN (preferred) or DBSCAN fallback
- **Thresholds:** Set `unknown_threshold` for unknown species detection
- **k-mer length:** Adjustable for feature extraction

## File Structure
- This module is typically used by higher-level scripts and dashboards in the `scripts/` folder.

## Requirements
- numpy, pandas, scikit-learn, umap-learn, hdbscan (optional), biopython

---
For more details, see the code comments and docstrings in `ai_edna_pipeline.py`.
