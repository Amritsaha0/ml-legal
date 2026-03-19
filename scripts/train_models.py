"""
scripts/train_models.py
Fine-tunes BERT for classification + IPC prediction,
trains Decision Tree for priority, and builds FAISS index.

Usage:
    python train_models.py                      # Train all
    python train_models.py --task classifier    # Train only classifier
    python train_models.py --task ipc           # Train only IPC model
    python train_models.py --task priority      # Train only priority model
    python train_models.py --task index         # Build FAISS index only
    python train_models.py --task all           # Train everything (default)
"""

import argparse
import json
import os
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from loguru import logger

# ── Path setup ──────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
DATA_PATH     = Path(__file__).parent.parent / "data" / "cases.csv"
JSON_PATH     = Path(__file__).parent.parent / "data" / "cases.json"
CACHE_DIR     = Path(__file__).parent.parent / "backend" / "model_cache"
FAISS_DIR     = Path(__file__).parent.parent / "backend" / "faiss_index"

CRIME_LABELS  = ["Theft", "Assault", "Cybercrime", "Fraud", "Burglary"]
IPC_LABELS    = [
    "IPC_379", "IPC_380", "IPC_381",
    "IPC_323", "IPC_324", "IPC_325", "IPC_326",
    "IPC_420", "IPC_468", "IPC_471",
    "IPC_66",  "IPC_66C", "IPC_66D",
    "IPC_457", "IPC_458", "IPC_459", "IPC_460",
]

CACHE_DIR.mkdir(parents=True, exist_ok=True)
FAISS_DIR.mkdir(parents=True, exist_ok=True)


# ═══════════════════════════════════════════════════════════════
#  PHASE 2 — FINE-TUNE BERT CLASSIFIER
# ═══════════════════════════════════════════════════════════════
def train_classifier():
    from transformers import (
        BertTokenizer, BertForSequenceClassification,
        TrainingArguments, Trainer,
    )
    from torch.utils.data import Dataset

    logger.info("=== Training Crime Classifier (BERT) ===")
    df = pd.read_csv(DATA_PATH)

    class CaseDataset(Dataset):
        def __init__(self, texts, labels, tokenizer):
            self.encodings = tokenizer(
                texts, truncation=True, padding=True,
                max_length=256, return_tensors="pt"
            )
            self.labels = torch.tensor(labels, dtype=torch.long)

        def __len__(self): return len(self.labels)

        def __getitem__(self, idx):
            return {
                "input_ids":      self.encodings["input_ids"][idx],
                "attention_mask": self.encodings["attention_mask"][idx],
                "labels":         self.labels[idx],
            }

    tokenizer = BertTokenizer.from_pretrained(
        "bert-base-uncased", cache_dir=str(CACHE_DIR)
    )
    label2id = {l: i for i, l in enumerate(CRIME_LABELS)}
    texts  = df["description"].tolist()
    labels = [label2id[c] for c in df["crime_type"]]

    # 90/10 split
    split = int(len(texts) * 0.9)
    train_ds = CaseDataset(texts[:split], labels[:split], tokenizer)
    eval_ds  = CaseDataset(texts[split:], labels[split:], tokenizer)

    model = BertForSequenceClassification.from_pretrained(
        "bert-base-uncased",
        num_labels=len(CRIME_LABELS),
        cache_dir=str(CACHE_DIR),
    )

    out_dir = str(CACHE_DIR / "classifier_finetuned")
    args = TrainingArguments(
        output_dir=out_dir,
        num_train_epochs=3,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=32,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        logging_steps=100,
        warmup_steps=200,
        weight_decay=0.01,
    )

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=train_ds,
        eval_dataset=eval_ds,
    )

    trainer.train()
    trainer.save_model(out_dir)
    tokenizer.save_pretrained(out_dir)
    logger.info(f"✅ Classifier saved to {out_dir}")


# ═══════════════════════════════════════════════════════════════
#  PHASE 5 — FINE-TUNE BERT FOR IPC MULTI-LABEL
# ═══════════════════════════════════════════════════════════════
def train_ipc_model():
    from transformers import (
        BertTokenizer, BertForSequenceClassification,
        TrainingArguments, Trainer,
    )
    from torch.utils.data import Dataset
    import torch.nn as nn

    logger.info("=== Training IPC Multi-Label Model (BERT + Sigmoid) ===")
    df = pd.read_csv(DATA_PATH)

    class IPCDataset(Dataset):
        def __init__(self, texts, labels, tokenizer):
            self.encodings = tokenizer(
                texts, truncation=True, padding=True,
                max_length=256, return_tensors="pt"
            )
            self.labels = torch.tensor(labels, dtype=torch.float)

        def __len__(self): return len(self.labels)

        def __getitem__(self, idx):
            return {
                "input_ids":      self.encodings["input_ids"][idx],
                "attention_mask": self.encodings["attention_mask"][idx],
                "labels":         self.labels[idx],
            }

    # Build multi-hot label vectors
    def to_multihot(ipc_str):
        vec = [0.0] * len(IPC_LABELS)
        for ipc in ipc_str.split("|"):
            if ipc in IPC_LABELS:
                vec[IPC_LABELS.index(ipc)] = 1.0
        return vec

    tokenizer = BertTokenizer.from_pretrained(
        "bert-base-uncased", cache_dir=str(CACHE_DIR)
    )
    texts  = df["description"].tolist()
    labels = [to_multihot(row) for row in df["ipc_sections"]]

    split = int(len(texts) * 0.9)
    train_ds = IPCDataset(texts[:split], labels[:split], tokenizer)
    eval_ds  = IPCDataset(texts[split:], labels[split:], tokenizer)

    model = BertForSequenceClassification.from_pretrained(
        "bert-base-uncased",
        num_labels=len(IPC_LABELS),
        problem_type="multi_label_classification",
        cache_dir=str(CACHE_DIR),
    )

    out_dir = str(CACHE_DIR / "ipc_model_finetuned")
    args = TrainingArguments(
        output_dir=out_dir,
        num_train_epochs=3,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=32,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        logging_steps=100,
    )

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=train_ds,
        eval_dataset=eval_ds,
    )

    trainer.train()
    trainer.save_model(out_dir)
    tokenizer.save_pretrained(out_dir)
    logger.info(f"✅ IPC model saved to {out_dir}")


# ═══════════════════════════════════════════════════════════════
#  PHASE 4 — TRAIN DECISION TREE PRIORITY MODEL
# ═══════════════════════════════════════════════════════════════
def train_priority_model():
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.preprocessing import LabelEncoder
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import classification_report

    logger.info("=== Training Priority Decision Tree ===")
    df = pd.read_csv(DATA_PATH)

    label_enc = LabelEncoder()
    label_enc.fit(CRIME_LABELS)
    df["crime_idx"] = label_enc.transform(df["crime_type"])

    priority_enc = LabelEncoder()
    priority_enc.fit(["LOW", "MEDIUM", "HIGH"])
    df["priority_idx"] = priority_enc.transform(df["priority"])

    features = df[["crime_idx", "severity", "case_age_days", "human_rights_flag"]].values
    targets  = df["priority_idx"].values

    X_train, X_test, y_train, y_test = train_test_split(
        features, targets, test_size=0.2, random_state=42
    )

    clf = DecisionTreeClassifier(max_depth=8, min_samples_leaf=5, random_state=42)
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    logger.info("\n" + classification_report(y_test, y_pred, target_names=["LOW", "MEDIUM", "HIGH"]))

    # Save
    with open(CACHE_DIR / "priority_model.pkl", "wb") as f:
        pickle.dump(clf, f)
    with open(CACHE_DIR / "priority_encoder.pkl", "wb") as f:
        pickle.dump(priority_enc, f)

    logger.info(f"✅ Priority model saved to {CACHE_DIR}")


# ═══════════════════════════════════════════════════════════════
#  PHASE 3 — BUILD FAISS INDEX
# ═══════════════════════════════════════════════════════════════
def build_faiss_index():
    import faiss
    from sentence_transformers import SentenceTransformer

    logger.info("=== Building FAISS Vector Index ===")
    if not JSON_PATH.exists():
        logger.error(f"JSON dataset not found at {JSON_PATH}. Run generate_dataset.py first.")
        return

    with open(JSON_PATH, "r") as f:
        cases = json.load(f)

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        cache_folder=str(CACHE_DIR),
    )

    texts = [c["description"][:512] for c in cases]
    logger.info(f"Encoding {len(texts)} cases...")

    batch_size = 256
    all_embeddings = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i: i + batch_size]
        embs  = model.encode(batch, normalize_embeddings=True, show_progress_bar=False)
        all_embeddings.append(embs)
        if (i // batch_size) % 5 == 0:
            logger.info(f"  {min(i+batch_size, len(texts))} / {len(texts)}")

    embeddings = np.vstack(all_embeddings).astype(np.float32)

    # Inner product index (works with normalized vectors = cosine similarity)
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    faiss.write_index(index, str(FAISS_DIR / "cases.index"))
    with open(FAISS_DIR / "case_store.json", "w") as f:
        json.dump(cases, f)

    logger.info(f"✅ FAISS index built with {index.ntotal} vectors → {FAISS_DIR}")


# ═══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train ML Legal System models")
    parser.add_argument(
        "--task",
        choices=["classifier", "ipc", "priority", "index", "all"],
        default="all",
    )
    args = parser.parse_args()

    task_map = {
        "classifier": train_classifier,
        "ipc":        train_ipc_model,
        "priority":   train_priority_model,
        "index":      build_faiss_index,
    }

    if args.task == "all":
        for name, fn in task_map.items():
            logger.info(f"\n{'='*60}\nRunning task: {name}\n{'='*60}")
            fn()
    else:
        task_map[args.task]()

    logger.info("\n✅ All requested training tasks complete.")
