"""
Dashboard dedicado ao recorte da camera 255 (EM Joao Costa), com os mesmos
filtros que o usuario aplicou no dashboard geral:
    Camera  : Ciga Joinville 255 EM Joao Costa 01
    Horario : todos
    Classe  : todas (bus, car, motorcycle, truck)
    Sentido : A>C, B>C, C>A, C>B

Os filtros continuam ajustaveis na barra lateral (pre-selecionados nesse
recorte), igual ao dashboard_od.py geral.

Uso:
    streamlit run dashboard_od_filtrado_255.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

EXCEL_PATH = Path("resultados_od/RESULTADO_FINAL_OD.xlsx")

DEFAULT_CAMERA = "Ciga Joinville 255 EM Joao Costa 01"
DEFAULT_HORARIOS = ["07h", "07h30", "08h", "08h30", "17h", "17h30", "18h", "18h30"]
DEFAULT_CLASSES = ["bus", "car", "motorcycle", "truck"]
DEFAULT_SENTIDOS = ["A > C", "B > C", "C > A", "C > B"]

st.set_page_config(page_title="Contagem OD - Camera 255 (filtrado)", layout="wide")


@st.cache_data
def load_data(path: Path, mtime: float):
    df = pd.read_excel(path, sheet_name="Detalhe OD")
    df["Sentido"] = df["Origem"] + " > " + df["Destino"]
    return df


def main():
    st.title("Contagem OD - Camera 255 (EM Joao Costa) - recorte filtrado")

    if not EXCEL_PATH.exists():
        st.error(f"Planilha nao encontrada: {EXCEL_PATH.resolve()}. Rode run_batch_od.py / consolidar_resultados_od.py primeiro.")
        return

    df = load_data(EXCEL_PATH, EXCEL_PATH.stat().st_mtime)

    st.sidebar.header("Filtros")
    cameras_disp = sorted(df["Camera"].unique())
    horarios_disp = sorted(df["Horario"].unique())
    classes_disp = sorted(df["Classe"].unique())
    sentidos_disp = sorted(df["Sentido"].unique())

    cameras = st.sidebar.multiselect("Camera", cameras_disp, default=[DEFAULT_CAMERA])
    horarios = st.sidebar.multiselect("Horario", horarios_disp, default=DEFAULT_HORARIOS)
    classes = st.sidebar.multiselect("Veiculo (classe)", classes_disp, default=DEFAULT_CLASSES)
    sentidos = st.sidebar.multiselect("Sentido (origem > destino)", sentidos_disp, default=DEFAULT_SENTIDOS)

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
        st.plotly_chart(fig, width="stretch")

    with c2:
        st.subheader("Total por horario")
        by_horario = filtered.groupby("Horario", as_index=False)["Quantidade"].sum()
        fig = px.bar(by_horario, x="Horario", y="Quantidade", text="Quantidade")
        st.plotly_chart(fig, width="stretch")

    st.subheader("Total por sentido (origem > destino)")
    by_sentido = filtered.groupby("Sentido", as_index=False)["Quantidade"].sum().sort_values("Quantidade", ascending=False)
    fig = px.bar(by_sentido, x="Sentido", y="Quantidade", text="Quantidade")
    st.plotly_chart(fig, width="stretch")

    st.divider()
    st.subheader("Detalhe (linhas filtradas)")
    st.dataframe(
        filtered[["Camera", "Horario", "Arquivo_Video", "Classe", "Origem", "Destino", "Sentido", "Quantidade"]]
        .sort_values(["Horario", "Classe"]),
        width="stretch",
        hide_index=True,
    )


if __name__ == "__main__":
    main()
