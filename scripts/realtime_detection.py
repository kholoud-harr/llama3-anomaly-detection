# Sprint 3 — Real-time Anomaly Detection

import os
import time
import json
import joblib
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.ensemble import IsolationForest

# -------------------------------------------------------
# 1. Configurations de base
# -------------------------------------------------------
DATA_DIR = "../data"
MODELS_DIR = "../models"
LOG_FILE = os.path.join(DATA_DIR, "HDFS_2k.log")  # fichier de logs source
RESULTS_FILE = os.path.join(MODELS_DIR, "stream_results.csv")

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
print("Initialisation du modèle...")

# Charger le modèle d'embedding et le modèle de détection
st_model = SentenceTransformer(MODEL_NAME)
iso = joblib.load(os.path.join(MODELS_DIR, "isolation_forest.joblib"))

# -------------------------------------------------------
# 2. Fonctions utilitaires
# -------------------------------------------------------
def clean_log(line: str) -> str:
    """Nettoyage rapide d'une ligne brute de log"""
    import re
    line = line.strip().lower()
    line = re.sub(r'\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}', '', line)
    line = re.sub(r'[^a-z0-9\s/_\-\.]', ' ', line)
    line = re.sub(r'\s+', ' ', line)
    return line.strip()

def predict_anomaly(log_line: str) -> float:
    """Retourne le score d'anomalie d'une ligne unique"""
    clean = clean_log(log_line)
    emb = st_model.encode([clean], normalize_embeddings=True)
    score = iso.decision_function(emb)[0]
    return score  # >0 = normal, <0 = anomalie

# -------------------------------------------------------
# 3. Simulation d’un flux de logs temps réel
# -------------------------------------------------------
def stream_logs(file_path: str, delay: float = 0.5):
    """Lit un fichier de logs ligne par ligne avec un délai"""
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            yield line.strip()
            time.sleep(delay)  # simulateur de streaming

# -------------------------------------------------------
# 4. Boucle principale de détection
# -------------------------------------------------------
print("Démarrage de la détection temps réel...\n")

stream_results = []
for i, log_line in enumerate(stream_logs(LOG_FILE, delay=0.3)):
    if not log_line:
        continue
    score = predict_anomaly(log_line)
    label = "NORMAL" if score > 0 else "ANOMALIE"
    print(f"[{i:04d}] {label} | score={score:.4f} | {log_line[:80]}")

    stream_results.append({"line_id": i, "log": log_line, "score": score, "status": label})
    if i % 50 == 0 and i > 0:
        pd.DataFrame(stream_results).to_csv(RESULTS_FILE, index=False)

print(f"\n Résultats sauvegardés dans : {RESULTS_FILE}")
