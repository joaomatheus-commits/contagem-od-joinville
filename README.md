# Contagem OD - Joinville

Dashboard de contagem Origem-Destino (OD) de veiculos (car, motorcycle, bus,
truck) em 3 cameras de monitoramento de transito em Joinville, gerado a
partir de deteccao + rastreamento (YOLO11m + ByteTrack) sobre 24 videos
(3 cameras x 8 horarios).

## Apps disponiveis

- `dashboard_od.py` - dashboard geral, com filtros de camera, horario,
  classe de veiculo e sentido (origem > destino).
- `dashboard_od_filtrado_255.py` - mesmo dashboard, mas com o recorte da
  camera 255 (EM Joao Costa) pre-selecionado.

## Rodar localmente

```
pip install -r requirements.txt
streamlit run dashboard_od.py
```

## Dados

`resultados_od/RESULTADO_FINAL_OD.xlsx` - planilha consolidada com os
resultados dos 24 videos (aba "Detalhe OD" usada pelos dashboards).
