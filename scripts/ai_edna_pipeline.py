import os
import io
import json
import math
import pickle
from collections import Counter
from typing import List, Tuple, Dict, Optional

import numpy as np
import pandas as pd
from Bio import SeqIO
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import pairwise_distances
import umap
try:
	import hdbscan  # Optional; may not be available on some Windows/Python combos
except Exception:  # pragma: no cover
	hdbscan = None
from sklearn.cluster import DBSCAN as SkDBSCAN


NUCLEOTIDES = "ATCG"

# Built-in minimal taxonomy map used when no CSV is supplied
DEFAULT_TAXONOMY: Dict[str, Dict[str, str]] = {
    "Chlorella_vulgaris": {
        "Domain": "Eukarya", "Kingdom": "Chlorophyta", "Phylum": "Chlorophyta",
        "Class": "Trebouxiophyceae", "Order": "Chlorellales", "Family": "Chlorellaceae",
        "Genus": "Chlorella", "Species": "Chlorella_vulgaris",
    },
    "Salmo_salar": {
        "Domain": "Eukarya", "Kingdom": "Animalia", "Phylum": "Chordata",
        "Class": "Actinopterygii", "Order": "Salmoniformes", "Family": "Salmonidae",
        "Genus": "Salmo", "Species": "Salmo_salar",
    },
    "Oncorhynchus_mykiss": {
        "Domain": "Eukarya", "Kingdom": "Animalia", "Phylum": "Chordata",
        "Class": "Actinopterygii", "Order": "Salmoniformes", "Family": "Salmonidae",
        "Genus": "Oncorhynchus", "Species": "Oncorhynchus_mykiss",
    },
    "Danio_rerio": {
        "Domain": "Eukarya", "Kingdom": "Animalia", "Phylum": "Chordata",
        "Class": "Actinopterygii", "Order": "Cypriniformes", "Family": "Cyprinidae",
        "Genus": "Danio", "Species": "Danio_rerio",
    },
    "Anguilla_anguilla": {
        "Domain": "Eukarya", "Kingdom": "Animalia", "Phylum": "Chordata",
        "Class": "Actinopterygii", "Order": "Anguilliformes", "Family": "Anguillidae",
        "Genus": "Anguilla", "Species": "Anguilla_anguilla",
    },
    "Vibrio_sp": {
        "Domain": "Bacteria", "Kingdom": "Bacteria", "Phylum": "Proteobacteria",
        "Class": "Gammaproteobacteria", "Order": "Vibrionales", "Family": "Vibrionaceae",
        "Genus": "Vibrio", "Species": "Vibrio_sp",
    },
    "Pseudomonas_sp": {
        "Domain": "Bacteria", "Kingdom": "Bacteria", "Phylum": "Proteobacteria",
        "Class": "Gammaproteobacteria", "Order": "Pseudomonadales", "Family": "Pseudomonadaceae",
        "Genus": "Pseudomonas", "Species": "Pseudomonas_sp",
    },
    "Pseudomonas_fluorescens": {
        "Domain": "Bacteria", "Kingdom": "Bacteria", "Phylum": "Proteobacteria",
        "Class": "Gammaproteobacteria", "Order": "Pseudomonadales", "Family": "Pseudomonadaceae",
        "Genus": "Pseudomonas", "Species": "Pseudomonas_fluorescens",
    },
    "Escherichia_coli": {
        "Domain": "Bacteria", "Kingdom": "Bacteria", "Phylum": "Proteobacteria",
        "Class": "Gammaproteobacteria", "Order": "Enterobacterales", "Family": "Enterobacteriaceae",
        "Genus": "Escherichia", "Species": "Escherichia_coli",
    },
    "Bacillus_sp": {
        "Domain": "Bacteria", "Kingdom": "Bacteria", "Phylum": "Firmicutes",
        "Class": "Bacilli", "Order": "Bacillales", "Family": "Bacillaceae",
        "Genus": "Bacillus", "Species": "Bacillus_sp",
    },
}


def clean_sequence(seq: str) -> str:
	seq = seq.upper().replace("\n", "").replace(" ", "")
	return "".join([c for c in seq if c in NUCLEOTIDES])


def validate_sequence(seq: str, min_len: int = 50) -> bool:
	return len(clean_sequence(seq)) >= min_len


def parse_fastq_bytes(file_bytes: bytes) -> List[Tuple[str, str]]:
	stream = io.StringIO(file_bytes.decode("utf-8", errors="ignore"))
	records = []
	for rec in SeqIO.parse(stream, "fastq"):
		records.append((rec.id, str(rec.seq)))
	return records


def generate_kmers(seq: str, k: int) -> List[str]:
	return [seq[i:i + k] for i in range(len(seq) - k + 1)] if len(seq) >= k else []


def kmer_vocab(k: int) -> List[str]:
	# Deterministic lexical order
	def build(prefix: str, depth: int) -> List[str]:
		if depth == 0:
			return [prefix]
		res = []
		for n in NUCLEOTIDES:
			res.extend(build(prefix + n, depth - 1))
		return res
	return build("", k)


def kmer_frequency_vector(seq: str, k: int = 6) -> np.ndarray:
	seq = clean_sequence(seq)
	kmers = generate_kmers(seq, k)
	if not kmers:
		return np.zeros((4 ** k,), dtype=np.float32)
	counts = Counter(kmers)
	vocab = kmer_frequency_vector._cache.get(k)
	if vocab is None:
		vocab = kmer_vocab(k)
		kmer_frequency_vector._cache[k] = vocab
	vec = np.zeros((len(vocab),), dtype=np.float32)
	denom = float(len(kmers))
	index = {mer: i for i, mer in enumerate(vocab)}
	for mer, cnt in counts.items():
		i = index.get(mer)
		if i is not None:
			vec[i] = cnt / denom
	return vec


kmer_frequency_vector._cache = {}


def batch_kmer_vectors(seqs: List[str], k: int = 6) -> np.ndarray:
	return np.vstack([kmer_frequency_vector(s, k) for s in seqs]) if seqs else np.zeros((0, 4 ** k), dtype=np.float32)


def legacy_gc_base_features(seq: str) -> np.ndarray:
	seq = clean_sequence(seq)
	if len(seq) == 0:
		return np.zeros((5,), dtype=np.float32)
	gc = (seq.count("G") + seq.count("C")) / len(seq)
	comp = [seq.count(b) / len(seq) for b in "ATCG"]
	return np.array([gc] + comp, dtype=np.float32)


def batch_legacy_features(seqs: List[str]) -> np.ndarray:
	return np.vstack([legacy_gc_base_features(s) for s in seqs]) if seqs else np.zeros((0, 5), dtype=np.float32)


class KnownSpeciesClassifier:
	def __init__(self, model: Optional[Pipeline] = None, encoder: Optional[LabelEncoder] = None, k: int = 6):
		self.model = model
		self.encoder = encoder or LabelEncoder()
		self.k = k
		self._feature_mode = "kmer"  # "kmer" or "legacy"
		self._expected_n_features = None

	@staticmethod
	def load_from_pickle(path: str) -> Optional["KnownSpeciesClassifier"]:
		if not os.path.exists(path):
			return None
		with open(path, "rb") as f:
			data = pickle.load(f)
			inst = KnownSpeciesClassifier(model=data.get("model"), encoder=data.get("encoder"))
			# Restore saved hyperparameters if available
			if "k" in data:
				inst.k = int(data["k"])  # type: ignore
			if "feature_mode" in data:
				inst._feature_mode = str(data["feature_mode"])  # type: ignore
			# Infer feature mode from model if possible
			model = inst.model
			try:
				nf = getattr(model, "n_features_in_", None)
				inst._expected_n_features = nf
				if nf == 5:
					inst._feature_mode = "legacy"
				elif nf is not None:
					# If k not saved, infer from nf
					try:
						if nf > 0 and abs(round(math.log(nf, 4)) - math.log(nf, 4)) < 1e-6:
							inst.k = int(round(math.log(nf, 4)))
						inst._feature_mode = "kmer"
					except Exception:
						pass
			except Exception:
				pass
			return inst

	def save_to_pickle(self, path: str) -> None:
		if self.model is None or self.encoder is None:
			raise RuntimeError("Model/encoder not initialized")
		os.makedirs(os.path.dirname(path), exist_ok=True)
		with open(path, "wb") as f:
			pickle.dump({
				"model": self.model,
				"encoder": self.encoder,
				"k": self.k,
				"feature_mode": self._feature_mode,
				"expected_n_features": self._expected_n_features,
			}, f)

	def train_from_labeled_csv(self, csv_path: str) -> bool:
		if not os.path.exists(csv_path):
			return False
		df = pd.read_csv(csv_path)
		label_col = None
		if {"sequence", "label"}.issubset(df.columns):
			label_col = "label"
		elif {"sequence", "species"}.issubset(df.columns):
			label_col = "species"
		else:
			return False
		seqs = [clean_sequence(s) for s in df["sequence"].tolist()]
		labels = df[label_col].astype(str).tolist()
		X = batch_kmer_vectors(seqs, self.k)
		y = self.encoder.fit_transform(labels)
		# Simple, fast linear classifier with class balance
		clf = LogisticRegression(max_iter=200, n_jobs=None, class_weight="balanced")
		clf.fit(X, y)
		self.model = clf
		return True

	def predict(self, seqs: List[str]) -> Dict[str, np.ndarray]:
		if self.model is None:
			raise RuntimeError("KnownSpeciesClassifier model is not initialized")
		# Choose feature space to match the trained model
		if self._feature_mode == "legacy" or self._expected_n_features == 5:
			X = batch_legacy_features(seqs)
		else:
			X = batch_kmer_vectors(seqs, self.k)
		proba = self.model.predict_proba(X)
		pred = np.argmax(proba, axis=1)
		labels = self.encoder.inverse_transform(pred)
		conf = proba[np.arange(len(pred)), pred]
		return {"labels": labels, "confidence": conf}


def train_and_save_known_classifier(
	csv_path: str,
	output_pickle: str,
	feature_mode: str = "kmer",
	k: int = 6,
	model_type: str = "logreg"
) -> str:
	"""Train a known-species classifier from labeled CSV and save it.

	CSV must have columns: sequence,label.
	feature_mode: "kmer" or "legacy" (GC + A/T/C/G).
	model_type: "logreg" or "rf" (random forest).
	"""
	if not os.path.exists(csv_path):
		raise FileNotFoundError(csv_path)
	df = pd.read_csv(csv_path)
	label_col = None
	if {"sequence", "label"}.issubset(df.columns):
		label_col = "label"
	elif {"sequence", "species"}.issubset(df.columns):
		label_col = "species"
	else:
		raise ValueError("CSV must contain columns: sequence,label or sequence,species")
	seqs = [clean_sequence(s) for s in df["sequence"].tolist()]
	labels = df[label_col].astype(str).tolist()
	if feature_mode == "legacy":
		X = batch_legacy_features(seqs)
	else:
		X = batch_kmer_vectors(seqs, k)
	enc = LabelEncoder()
	y = enc.fit_transform(labels)
	if model_type == "rf":
		from sklearn.ensemble import RandomForestClassifier
		clf = RandomForestClassifier(
			n_estimators=400,
			random_state=42,
			n_jobs=-1,
			class_weight="balanced_subsample",
			max_depth=None,
			min_samples_split=2,
		)
	else:
		clf = LogisticRegression(max_iter=400, n_jobs=None, class_weight="balanced")
	clf.fit(X, y)
	cls = KnownSpeciesClassifier(model=clf, encoder=enc, k=k)
	cls._feature_mode = feature_mode
	cls._expected_n_features = X.shape[1]
	cls.save_to_pickle(output_pickle)
	return output_pickle


class UnsupervisedNoveltyDetector:
	def __init__(self, n_neighbors: int = 15, min_dist: float = 0.1, min_cluster_size: int = 10):
		self._base_n_neighbors = n_neighbors
		self._min_dist = min_dist
		self.reducer = umap.UMAP(n_neighbors=n_neighbors, min_dist=min_dist, n_components=2, metric="cosine")
		self.min_cluster_size = min_cluster_size
		self.embedding_ = None
		self.labels_ = None
		self.outlier_scores_ = None

	def fit(self, X: np.ndarray) -> None:
		if X.shape[0] == 0:
			self.embedding_ = np.zeros((0, 2))
			self.labels_ = np.array([])
			self.outlier_scores_ = np.array([])
			return
		n_samples = int(X.shape[0])
		# Adjust UMAP neighbors for tiny batches
		nn = max(2, min(self._base_n_neighbors, n_samples - 1))
		if getattr(self.reducer, 'n_neighbors', None) != nn:
			self.reducer = umap.UMAP(n_neighbors=nn, min_dist=self._min_dist, n_components=2, metric="cosine")
		self.embedding_ = self.reducer.fit_transform(X)
		if hdbscan is not None:
			# Ensure min_samples is valid for small datasets
			min_samples = max(1, min(self.min_cluster_size, n_samples - 1))
			min_cluster_size = max(2, min(self.min_cluster_size, n_samples))
			clusterer = hdbscan.HDBSCAN(min_cluster_size=min_cluster_size, min_samples=min_samples, metric="euclidean", prediction_data=True)
			clusterer.fit(self.embedding_)
			self.labels_ = clusterer.labels_
			try:
				self.outlier_scores_ = hdbscan.outlier_scores_(clusterer)
			except Exception:
				self.outlier_scores_ = np.zeros((len(self.labels_),))
		else:
			# Fallback: sklearn DBSCAN clustering without outlier scores
			eps = 0.5
			min_samples = max(1, min(self.min_cluster_size, n_samples - 1))
			clusterer = SkDBSCAN(eps=eps, min_samples=min_samples)
			self.labels_ = clusterer.fit_predict(self.embedding_)
			self.outlier_scores_ = np.zeros((len(self.labels_),))

	def get_results(self) -> Dict[str, np.ndarray]:
		labels = self.labels_ if self.labels_ is not None else np.array([])
		return {
			"embedding": self.embedding_,
			"labels": labels,
			"outlier_scores": self.outlier_scores_ if self.outlier_scores_ is not None else np.zeros((len(labels),)),
		}


def compute_biodiversity_metrics(species_series: pd.Series) -> Dict[str, float]:
	counts = species_series.value_counts()
	N = counts.sum()
	if N == 0:
		return {"Species Richness": 0, "Shannon Diversity": 0.0, "Simpson Diversity": 0.0, "Evenness": 0.0}
	p = counts / N
	shannon = float(-(p * np.log2(p)).sum()) if len(p) > 0 else 0.0
	simpson = float(1.0 - (p ** 2).sum()) if len(p) > 0 else 0.0
	evenness = float(shannon / np.log2(len(p))) if len(p) > 1 else 0.0
	return {
		"Species Richness": int(len(p)),
		"Shannon Diversity": round(shannon, 3),
		"Simpson Diversity": round(simpson, 3),
		"Evenness": round(evenness, 3),
	}


def estimate_abundance(ids: List[str], species: List[str]) -> pd.DataFrame:
	df = pd.DataFrame({"id": ids, "species": species})
	counts = df.groupby("species").size().rename("count").reset_index()
	total = counts["count"].sum()
	counts["relative_abundance"] = counts["count"] / total if total > 0 else 0.0
	return counts.sort_values("count", ascending=False).reset_index(drop=True)


def load_species_taxonomy(csv_path: Optional[str]) -> Optional[pd.DataFrame]:
	"""Load optional taxonomy table mapping species to hierarchical ranks.

	Expected columns (case-insensitive accepted):
	Domain, Kingdom, Phylum, Class, Order, Family, Genus, Species
	
	Returns a normalized dataframe with those columns if available.
	"""
	if not csv_path or not os.path.exists(csv_path):
		return None
	df = pd.read_csv(csv_path)
	# Normalize column names
	col_map = {c.lower(): c for c in df.columns}
	# Ensure Species column exists
	if "species" not in col_map:
		# Try label column fallback
		if "label" in col_map:
			df = df.rename(columns={col_map["label"]: "Species"})
		else:
			return None
	# Standardize expected set
	expected = ["Domain", "Kingdom", "Phylum", "Class", "Order", "Family", "Genus", "Species"]
	rename = {}
	for name in expected:
		ln = name.lower()
		if ln in col_map:
			rename[col_map[ln]] = name
	if rename:
		df = df.rename(columns=rename)
	# Keep only expected columns that exist
	keep = [c for c in expected if c in df.columns]
	return df[keep].drop_duplicates(subset=[c for c in ["Species"] if c in df.columns])


def enrich_records_with_taxonomy(records_df: pd.DataFrame, taxonomy_df: Optional[pd.DataFrame]) -> pd.DataFrame:
	"""Join taxonomy columns into records by predicted species when available."""
	if taxonomy_df is None or "Species" not in taxonomy_df.columns:
		return records_df
	# Avoid clobbering; work on a copy
	df = records_df.copy()
	if "predicted_species" not in df.columns:
		return df
	merged = df.merge(taxonomy_df, how="left", left_on="predicted_species", right_on="Species")
	return merged


def full_analysis_from_fastq_bytes(
	fastq_bytes: bytes,
	classifier_pickle_path: Optional[str] = None,
	labeled_csv_path: Optional[str] = None,
	taxonomy_csv_path: Optional[str] = None,
	unknown_threshold: float = 0.7,
	k: int = 6,
	min_cluster_size: int = 10
) -> Dict:
	# Parse
	records = parse_fastq_bytes(fastq_bytes)
	ids = [r[0] for r in records]
	seqs = [clean_sequence(r[1]) for r in records]
	valid_mask = [validate_sequence(s) for s in seqs]
	ids = [i for i, ok in zip(ids, valid_mask) if ok]
	seqs = [s for s, ok in zip(seqs, valid_mask) if ok]

	# Features
	X = batch_kmer_vectors(seqs, k)

	# Known species classification
	cls = None
	if classifier_pickle_path and os.path.exists(classifier_pickle_path):
		cls = KnownSpeciesClassifier.load_from_pickle(classifier_pickle_path)
	else:
		cls = KnownSpeciesClassifier(k=k)
		if labeled_csv_path:
			cls.train_from_labeled_csv(labeled_csv_path)

	# Predicted labels and confidences
	pred_labels = ["Unknown"] * len(seqs)
	conf = np.zeros((len(seqs),), dtype=np.float32)
	decision_labels = ["Unknown"] * len(seqs)
	if cls and cls.model is not None:
		res = cls.predict(seqs)
		pred_labels = res["labels"].tolist()  # always keep top-1 species
		conf = res["confidence"]
		# Separate decision flag based on threshold
		decision_labels = [lbl if c >= unknown_threshold else "Unknown" for lbl, c in zip(pred_labels, conf)]

	# Unsupervised novelty detection
	unsup = UnsupervisedNoveltyDetector(min_cluster_size=min_cluster_size)
	unsup.fit(X)
	unsup_res = unsup.get_results()

	# Abundance
	abundance_df = estimate_abundance(ids, pred_labels)

	# Biodiversity
	biodiv = compute_biodiversity_metrics(pd.Series(pred_labels))

	# Assemble report
	records_df = pd.DataFrame({
		"id": ids,
		"sequence": seqs,
		"predicted_species": pred_labels,  # top-1 species from classifier
		"confidence": [float(x) for x in conf],  # probability of top-1
		"decision": decision_labels,  # 'Unknown' if below threshold
		"cluster": unsup_res["labels"].tolist() if len(seqs) else [],
		"outlier_score": [float(x) for x in (unsup_res["outlier_scores"] if unsup_res["outlier_scores"] is not None else np.zeros((len(seqs),)))]
	})

	# Novelty score (0-1)
	if len(records_df) > 0:
		out_scores = records_df["outlier_score"].values.astype(float)
		if np.nanmax(out_scores) > 0:
			# Use HDBSCAN outlier scores scaled to 0-1 if needed
			maxv = np.nanmax(out_scores)
			records_df["novelty_score"] = (out_scores / (maxv if maxv > 0 else 1.0)).astype(float)
		else:
			# Fallback: kNN distance novelty in embedding space
			emb = unsup_res["embedding"] if unsup_res["embedding"] is not None else None
			if emb is not None and len(emb) > 1:
				dists = pairwise_distances(emb, metric="euclidean")
				k_eff = max(1, min(10, dists.shape[0] - 1))
				# Exclude self (0) then take mean of k nearest
				knn = np.sort(dists, axis=1)[:, 1:k_eff + 1]
				knn_mean = knn.mean(axis=1)
				mn, mx = float(np.nanmin(knn_mean)), float(np.nanmax(knn_mean))
				norm = (knn_mean - mn) / (mx - mn + 1e-8)
				records_df["novelty_score"] = norm.astype(float)
			else:
				records_df["novelty_score"] = out_scores

	# Enrich with taxonomy if provided
	tax_df = load_species_taxonomy(taxonomy_csv_path)
	if tax_df is None:
		# Build minimal taxonomy df from defaults for species present
		unique_species = sorted(set(records_df["predicted_species"].tolist()))
		rows = [DEFAULT_TAXONOMY[s] for s in unique_species if s in DEFAULT_TAXONOMY]
		if rows:
			tax_df = pd.DataFrame(rows)
	records_df = enrich_records_with_taxonomy(records_df, tax_df)

	return {
		"records": records_df,
		"embedding": unsup_res["embedding"],
		"abundance": abundance_df,
		"biodiversity": biodiv,
	}


