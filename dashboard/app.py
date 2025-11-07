# Sprint 3 — Real-time Anomaly Detection Dashboard

import os
import time
import pandas as pd
import streamlit as st
import plotly.express as px

# -------------------------------------------------------
# 1. Configuration de la page
# -------------------------------------------------------
st.set_page_config(
    page_title="Anomaly Detection Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Real-Time Log Anomaly Detection Dashboard")

DATA_FILE = "models/stream_results.csv"


# -------------------------------------------------------
# 2. Vérification des fichiers
# -------------------------------------------------------
if not os.path.exists(DATA_FILE):
    st.error("Aucun fichier de résultats trouvé. Lance d'abord realtime_detection.py dans /scripts.")
    st.stop()

# -------------------------------------------------------
# 3. Fonctions utilitaires
# -------------------------------------------------------
def load_data():
    df = pd.read_csv(DATA_FILE)
    df["timestamp"] = pd.to_datetime(df["line_id"], unit="s", origin="2024-01-01", errors="coerce")
    return df

# -------------------------------------------------------
# 4. Affichage du tableau de bord dynamique
# -------------------------------------------------------
placeholder = st.empty()

while True:
    df = load_data()
    total_logs = len(df)
    anomalies = (df["status"] == "ANOMALIE").sum()
    anomaly_rate = round(anomalies / total_logs * 100, 2) if total_logs > 0 else 0.0

    with placeholder.container():
        # ====== Ligne 1 : Statistiques clés ======
        col1, col2, col3 = st.columns(3)
        col1.metric("Total des logs analysés", total_logs)
        col2.metric("Anomalies détectées", anomalies)
        col3.metric("Taux d’anomalies (%)", f"{anomaly_rate}")

        st.markdown("---")

        # ====== Ligne 2 : Graphique temps réel des scores ======
        if "score" in df.columns:
            fig = px.line(
                df.tail(300),
                x="line_id",
                y="score",
                title="Évolution des scores d’anomalie (IsolationForest)",
                color="status",
                color_discrete_map={"NORMAL": "green", "ANOMALIE": "red"}
            )
            fig.update_layout(height=400, template="plotly_dark", xaxis_title="ID Log", yaxis_title="Score d'anomalie")
            st.plotly_chart(fig, use_container_width=True)

        # ====== Ligne 3 : Filtres + Table ======
        st.markdown("### Logs récents")
        status_filter = st.multiselect(
            "Filtrer par statut :", ["NORMAL", "ANOMALIE"], default=["NORMAL", "ANOMALIE"]
        )
        filtered_df = df[df["status"].isin(status_filter)]

        st.plotly_chart(fig, use_container_width=True, key=f"chart_{len(df)}")

    # Rafraîchissement toutes les 3 secondes
    time.sleep(3)
