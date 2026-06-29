"""
Dashboard interativo dos resultados da contagem OD (Origem-Destino), com
filtros combinados de camera, horario, classe de veiculo e sentido
(origem->destino).

Le diretamente resultados_od/RESULTADO_FINAL_OD.xlsx (aba "Detalhe OD"),
gerado por run_batch_od.py / consolidar_resultados_od.py.

Uso:
    streamlit run dashboard_od.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

EXCEL_PATH = Path("resultados_od/RESULTADO_FINAL_OD.xlsx")

st.set_page_config(page_title="Contagem OD - Dashboard", layout="wide")


@st.cache_data
def load_data(path: Path, mtime: float):
    df = pd.read_excel(path, sheet_name="Detalhe OD")
    df["Sentido"] = df["Origem"] + " > " + df["Destino"]
    return df


def main():
    st.title("Contagem OD - Joinville (3 cameras)")

    if not EXCEL_PATH.exists():
        st.error(f"Planilha nao encontrada: {EXCEL_PATH.resolve()}. Rode run_batch_od.py / consolidar_resultados_od.py primeiro.")
        return

    df = load_data(EXCEL_PATH, EXCEL_PATH.stat().st_mtime)

    st.sidebar.header("Filtros")
    cameras = st.sidebar.multiselect("Camera", sorted(df["Camera"].unique()), default=sorted(df["Camera"].unique()))
    horarios = st.sidebar.multiselect("Horario", sorted(df["Horario"].unique()), default=sorted(df["Horario"].unique()))
    classes = st.sidebar.multiselect("Veiculo (classe)", sorted(df["Classe"].unique()), default=sorted(df["Classe"].unique()))
    sentidos = st.sidebar.multiselect("Sentido (origem > destino)", sorted(df["Sentido"].unique()), default=sorted(df["Sentido"].unique()))

    filtered = df[
        df["Camera"].isin(cameras)
        & df["Horario"].isin(horarios)
        & df["Classe"].isin(classes)
        & df["Sentido"].isin(sentidos)
    ]

    total = int(filtered["Quantidade"].sum())
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total de veiculos", total)
    col2.metric("Cameras selecionadas", len(cameras))
    col3.metric("Horarios selecionados", len(horarios))
    col4.metric("Sentidos selecionados", len(sentidos))

    st.divider()

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Total por classe de veiculo")
        by_classe = filtered.groupby("Classe", as_index=False)["Quantidade"].sum().sort_values("Quantidade", ascending=False)
        fig = px.bar(by_classe, x="Classe", y="Quantidade", color="Classe", text="Quantidade")
        st.plotly_chart(fig, width='stretch')

    with c2:
        st.subheader("Total por horario")
        by_horario = filtered.groupby("Horario", as_index=False)["Quantidade"].sum()
        fig = px.bar(by_horario, x="Horario", y="Quantidade", text="Quantidade")
        st.plotly_chart(fig, width='stretch')

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Total por camera")
        by_camera = filtered.groupby("Camera", as_index=False)["Quantidade"].sum().sort_values("Quantidade", ascending=False)
        fig = px.bar(by_camera, x="Quantidade", y="Camera", orientation="h", text="Quantidade")
        st.plotly_chart(fig, width='stretch')

    with c4:
        st.subheader("Total por sentido (origem > destino)")
        by_sentido = filtered.groupby(["Camera", "Sentido"], as_index=False)["Quantidade"].sum().sort_values("Quantidade", ascending=False)
        fig = px.bar(by_sentido, x="Quantidade", y="Sentido", color="Camera", orientation="h", text="Quantidade")
        st.plotly_chart(fig, width='stretch')

    st.divider()
    st.subheader("Detalhe (linhas filtradas)")
    st.dataframe(
        filtered[["Camera", "Horario", "Arquivo_Video", "Classe", "Origem", "Destino", "Quantidade"]]
        .sort_values(["Camera", "Horario", "Classe"]),
        width='stretch',
        hide_index=True,
    )


if __name__ == "__main__":
    main()
