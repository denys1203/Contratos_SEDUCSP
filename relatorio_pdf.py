#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Relatório Executivo em PDF — SEDUC (Diagnóstico de Contratos)
Gera um PDF profissional com KPIs + gráficos e tabelas principais.

Requisitos:
  pip install pandas numpy plotly kaleido reportlab

Arquivos opcionais (para o cabeçalho):
  assets/sp_logo.png   -> logo pequeno
  assets/og_image.jpg  -> imagem de capa (lado direito do cabeçalho)

Saída:
  relatorio_contratos.pdf (na mesma pasta)
"""

import os, re, math
from datetime import date, datetime
import numpy as np
import pandas as pd

# ----------- Gráficos (Plotly) -----------
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

# ----------- PDF (ReportLab) -----------
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)
from reportlab.pdfgen import canvas

# ---------- Config gerais ----------
DEFAULT_CSV_PATH = "Dados CED 12.08.csv"
OUT_PDF = "relatorio_contratos.pdf"
ASSETS_DIR = "assets"
LOGO_PATH = os.path.join(ASSETS_DIR, "sp_logo.png")
COVER_IMG = os.path.join(ASSETS_DIR, "og_image.jpg")

PRIMARY = "#1f2937"   # text
ACCENT  = "#2563eb"   # azul
LIGHT   = "#f3f4f6"
GRAY    = "#6b7280"

px.defaults.template = "plotly_white"

# ---------- Utilidades ----------
def detect_header_row(csv_path, encodings=("utf-8-sig","latin1"), seps=(";",",")):
    for enc in encodings:
        try:
            with open(csv_path, "r", encoding=enc, errors="ignore") as f:
                lines = [next(f) for _ in range(20)]
        except Exception:
            continue
        for sep in seps:
            for i, line in enumerate(lines):
                if "ID Contrato" in line and ("Unidade Gestora" in line or "Assunto Planejado" in line):
                    return i, enc, sep
    return 1, "utf-8-sig", ";"

def parse_brl_money(value):
    if pd.isna(value): return np.nan
    s = str(value).strip()
    if not s: return np.nan
    s = re.sub(r"[Rr]\$ ?", "", s).replace(".", "").replace(",", ".")
    try: return float(s)
    except: return np.nan

def to_date_flex(s):
    return pd.to_datetime(s, dayfirst=True, errors="coerce")

def brl_fmt(x):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "—"
    return f"R$ {x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def brl_short(x):
    if pd.isna(x): return "R$ —"
    absx = abs(x)
    if absx >= 1e9:  v = x/1e9;  suf="B"
    elif absx >= 1e6: v = x/1e6; suf="M"
    elif absx >= 1e3: v = x/1e3; suf="K"
    else: return brl_fmt(x)
    # separador BR
    s = f"{v:.1f}".replace(".", ",")
    return f"R$ {s}{suf}"

def categorize_days_left(d):
    if pd.isna(d): return "Sem data"
    d=int(d)
    if d<=30: return "Urgente (≤30)"
    if d<=90: return "Atenção (31–90)"
    if d<=180:return "Planejamento (91–180)"
    return "Conforto (>180)"

# ---------- Carga & preparação ----------
def load_and_prepare(csv_path=DEFAULT_CSV_PATH):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Arquivo não encontrado: {csv_path}")

    hdr_row, enc, sep = detect_header_row(csv_path)
    try:
        df = pd.read_csv(csv_path, sep=sep, header=hdr_row, encoding=enc, dtype=str)
    except Exception:
        df = pd.read_csv(csv_path, sep=";", header=hdr_row, encoding="latin1", dtype=str)

    df.columns = [c.strip().replace("  ", " ") for c in df.columns]
    colmap = {
        "ID Contrato": "id_contrato",
        "ID Assunto": "id_assunto",
        "Unidade Gestora": "ug",
        "Processo": "processo",
        "Nº Contrato": "n_contrato",
        "Assunto Planejado": "assunto",
        "Natureza": "natureza",
        "Código de processo SemPapel/ SEI": "sei",
        "Início da Vigência": "inicio",
        "Final da Vigência": "fim",
        "Qtde Dias Vencimento Vigência": "dias_vencer_informado",
        "Valor do Contrato": "valor",
        "Credor": "credor",
        "CNPJ": "cnpj",
        "Data Originária": "data_originaria",
        "Escolas Atendidas": "escolas_atendidas",
        "Resumo": "resumo",
        "Justificativa": "justificativa",
        "Status": "status",
        "Status do Contrato": "status",
    }
    df = df.rename(columns={k:v for k,v in colmap.items() if k in df.columns})

    for c in ["id_contrato","assunto","ug","processo","n_contrato","natureza","sei","credor","cnpj","resumo","justificativa","status"]:
        if c in df: df[c] = df[c].astype("string").str.strip()

    if "valor" in df:
        df["valor_num"] = df["valor"].map(parse_brl_money).astype(float)

    for c in ["inicio","fim","data_originaria"]:
        if c in df: df[c] = to_date_flex(df[c])

    if "escolas_atendidas" in df:
        df["escolas_atendidas"] = pd.to_numeric(
            df["escolas_atendidas"].astype(str).str.replace(r"\D","", regex=True),
            errors="coerce"
        ).astype("Int64")

    today = pd.Timestamp(date.today())
    if {"inicio","fim"}.issubset(df.columns):
        df["vigencia_dias"]  = (df["fim"] - df["inicio"]).dt.days
        df["dias_faltantes"] = (df["fim"] - today).dt.days
        df["dias_consumidos"]= (today - df["inicio"]).dt.days
        df["pct_vig_consumida"] = (df["dias_consumidos"] / df["vigencia_dias"]).replace([np.inf,-np.inf], np.nan)
        df.loc[df["dias_faltantes"]>3650, "dias_faltantes"] = np.nan
        df.loc[df["dias_faltantes"]<-3650,"dias_faltantes"] = np.nan
        df["faixa_prazo"] = df["dias_faltantes"].map(categorize_days_left)
        df["_period_fim"] = df["fim"].dt.to_period("M")

    if {"valor_num","vigencia_dias"}.issubset(df.columns):
        safe_vig = df["vigencia_dias"].replace(0, np.nan)
        df["burn_rate_dia"] = df["valor_num"] / safe_vig

    return df

# ---------- Métricas ----------
def kpis(df):
    total_valor = df["valor_num"].sum(min_count=1)
    total_qtd   = len(df)
    def soma_dias(dmax):
        m = (df["dias_faltantes"]>=0) & (df["dias_faltantes"]<=dmax)
        return df.loc[m,"valor_num"].sum(min_count=1), int(m.sum())
    v30,q30 = soma_dias(30)
    v60,q60 = soma_dias(60)
    v90,q90 = soma_dias(90)
    return dict(total_valor=total_valor,total_qtd=total_qtd,
                v30=v30,q30=q30,v60=v60,q60=q60,v90=v90,q90=q90)

# ---------- Gráficos (PNG) ----------
def ensure_kaleido():
    try:
        pio.kaleido.scope  # type: ignore
        return True
    except Exception:
        # Tenta inicializar escopo (Plotly >=5)
        try:
            pio.kaleido.scope.default_format = "png"  # noqa
            return True
        except Exception:
            return False

def save_fig(fig, path, width=1280, height=720, scale=2):
    fig.update_layout(
        font=dict(size=16, color=PRIMARY),
        title_font=dict(size=22, color=PRIMARY),
        legend=dict(font=dict(size=16)),  # antes 14
        margin=dict(l=40, r=24, t=64, b=44)
    )
    fig.write_image(path, width=width, height=height, scale=scale, engine="kaleido")

def fig_treemap_area(df, out_path):
    g = (df.groupby("assunto", dropna=True)["valor_num"]
           .sum().sort_values(ascending=False).reset_index())
    if len(g) == 0:
        save_blank(out_path, "Sem dados para treemap")
        return
    fig = px.treemap(
        g, path=["assunto"], values="valor_num",
        title="Distribuição por área (Assunto Planejado)"
    )
    # Rótulos maiores e com valor
    fig.update_traces(
        texttemplate="%{label}<br>R$ %{value:,.0f}",
        textfont=dict(size=18),
        hovertemplate="<b>%{label}</b><br>Valor: R$ %{value:,.2f}<extra></extra>"
    )
    save_fig(fig, out_path, height=700)

def fig_heatmap_mes(df, out_path):
    if not {"fim", "valor_num"}.issubset(df.columns):
        save_blank(out_path, "Sem dados para heatmap")
        return

    d = df.dropna(subset=["fim", "valor_num"]).copy()
    if d.empty:
        save_blank(out_path, "Sem dados para heatmap")
        return

    d["ano"] = d["fim"].dt.year
    d["mes_num"] = d["fim"].dt.month
    d["mes"] = pd.to_datetime(d["mes_num"], format="%m").dt.strftime("%b").str.title()

    g = d.groupby(["ano", "mes_num", "mes"], as_index=False)["valor_num"].sum()

    meses_ord = ["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"]
    fig = px.density_heatmap(
        g, x="mes", y="ano", z="valor_num",
        category_orders={"mes": meses_ord},
        color_continuous_scale="Blues",
        title="Vencimentos por mês (valor total)"
    )
    fig.update_coloraxes(colorbar_title="Valor (R$)")
    fig.update_layout(yaxis=dict(type="category", autorange="reversed"))  # anos de cima p/ baixo
    save_fig(fig, out_path, height=560)

def fig_top_credores(df, out_path, topn=10):
    g = df.groupby("credor", dropna=True)["valor_num"].sum().sort_values(ascending=False).head(topn).reset_index()
    if len(g)==0:
        save_blank(out_path, "Sem dados de credores")
        return
    fig = px.bar(g, x="credor", y="valor_num", title=f"Principais credores por valor (Top {topn})")
    fig.update_layout(xaxis_title="Credor", yaxis_title="Valor (R$)")
    fig.update_xaxes(tickangle=35)
    save_fig(fig, out_path, height=560)

def fig_ug_90d(df, out_path, topn=15):
    m = (df["dias_faltantes"]>=0) & (df["dias_faltantes"]<=90)
    g = df.loc[m].groupby("ug", dropna=True)["valor_num"].sum().sort_values(ascending=False).head(topn).reset_index()
    if len(g)==0:
        save_blank(out_path, "Sem UG com vencimento ≤90d")
        return
    fig = px.bar(g, x="ug", y="valor_num", title=f"Valor a vencer (≤90 dias) por UG (Top {topn})")
    fig.update_layout(xaxis_title="UG", yaxis_title="Valor (R$)")
    fig.update_xaxes(tickangle=35)
    save_fig(fig, out_path, height=560)

def fig_scatter_urgencia(df, out_path):
    sc = df.dropna(subset=["dias_faltantes"]).copy()
    sc = sc[(sc["dias_faltantes"]>=0) & (sc["dias_faltantes"]<=365*4)]
    if len(sc)==0:
        save_blank(out_path, "Sem pontos para dispersão")
        return
    fig = px.scatter(sc, x="dias_faltantes", y="escolas_atendidas", size="valor_num",
                     color="faixa_prazo", title="Urgência × Impacto",
                     labels={"dias_faltantes":"Dias p/ vencer", "escolas_atendidas":"Escolas"})
    fig.update_layout(legend_title_text="Prazo")
    save_fig(fig, out_path, height=560)

def save_blank(path, msg):
    fig = go.Figure().update_layout(title=msg)
    save_fig(fig, path, height=300)

# ---------- PDF helpers ----------
def pdf_header(canvas, doc):
    canvas.saveState()
    W, H = A4

    # Faixa superior (mais alta)
    bar_h = 2.3*cm
    canvas.setFillColor(colors.HexColor(ACCENT))
    canvas.rect(0, H-bar_h, W, bar_h, stroke=0, fill=1)

    # Título à esquerda (novo nome do relatório)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 16)
    canvas.drawString(1.4*cm, H-1.0*cm, "Contratos — vencimentos, informações e forecasting")

    # Data e autor à direita (em duas linhas)
    today = datetime.now().strftime("%d/%m/%Y")
    canvas.setFont("Helvetica", 10)
    canvas.drawRightString(W-1.5*cm, H-0.95*cm, today)
    canvas.setFont("Helvetica", 10)
    canvas.drawRightString(W-1.5*cm, H-1.45*cm, "Gerado por Denys Santos")

    # Logo (se existir), com área reservada
    if os.path.exists(LOGO_PATH):
        try:
            canvas.drawImage(
                LOGO_PATH, W-3.2*cm, H-2.05*cm,
                width=1.8*cm, height=1.35*cm,
                preserveAspectRatio=True, mask='auto'
            )
        except Exception:
            pass

    # Numeração de página
    canvas.setFillColor(colors.HexColor(GRAY))
    canvas.setFont("Helvetica", 9)
    canvas.drawRightString(W-1.2*cm, 1.0*cm, f"Página {doc.page}")
    canvas.restoreState()

def make_table(data, col_widths=None, align="LEFT", header=True, zebra=True):
    tbl = Table(data, colWidths=col_widths, hAlign=align)
    style = [
        ("FONT", (0,0), (-1,-1), "Helvetica", 10),
        ("TEXTCOLOR", (0,0), (-1,-1), colors.HexColor(PRIMARY)),
        ("LEFTPADDING",(0,0),(-1,-1),6), ("RIGHTPADDING",(0,0),(-1,-1),6),
        ("TOPPADDING",(0,0),(-1,-1),6), ("BOTTOMPADDING",(0,0),(-1,-1),6),
        ("LINEBEFORE", (0,0), (-1,-1), 0.25, colors.HexColor("#e5e7eb")),
        ("LINEAFTER",  (0,0), (-1,-1), 0.25, colors.HexColor("#e5e7eb")),
        ("LINEABOVE",  (0,0), (-1,0),  0.8, colors.HexColor("#e5e7eb")),
        ("LINEBELOW",  (0,-1),(-1,-1), 0.8, colors.HexColor("#e5e7eb")),
    ]
    if header:
        style += [
            ("BACKGROUND",(0,0),(-1,0), colors.HexColor(LIGHT)),
            ("FONT", (0,0), (-1,0), "Helvetica-Bold", 10),
        ]
    if zebra and len(data)>2:
        for r in range(1, len(data)):
            if r%2==1:
                style.append(("BACKGROUND",(0,r),(-1,r), colors.whitesmoke))
    tbl.setStyle(TableStyle(style))
    return tbl

# ---------- Relatório ----------
def build_pdf(csv_path=DEFAULT_CSV_PATH, out_pdf=OUT_PDF):
    df = load_and_prepare(csv_path)
    metrics = kpis(df)

    has_kaleido = ensure_kaleido()
    if not has_kaleido:
        print("\n[AVISO] Para exportar os gráficos, instale:  pip install -U kaleido\n"
              "O relatório será gerado, mas gráficos podem faltar.\n")

    # Exporta gráficos (PNG)
    os.makedirs("temp_figs", exist_ok=True)
    p_treemap = "temp_figs/treemap_area.png"
    p_heat    = "temp_figs/heatmap_mes.png"
    p_credo   = "temp_figs/top_credores.png"
    p_ug90    = "temp_figs/ug_90d.png"
    p_scatt   = "temp_figs/scatter_urg_imp.png"

    try: fig_treemap_area(df, p_treemap)
    except Exception as e: print("[warn] treemap:", e)
    try: fig_heatmap_mes(df, p_heat)
    except Exception as e: print("[warn] heatmap:", e)
    try: fig_top_credores(df, p_credo)
    except Exception as e: print("[warn] credores:", e)
    try: fig_ug_90d(df, p_ug90)
    except Exception as e: print("[warn] ug90:", e)
    try: fig_scatter_urgencia(df, p_scatt)
    except Exception as e: print("[warn] scatter:", e)

    # --------- PDF doc -----------
    doc = SimpleDocTemplate(
        out_pdf, pagesize=A4,
        topMargin=2.8*cm, bottomMargin=1.6*cm, leftMargin=1.5*cm, rightMargin=1.5*cm
    )
    story = []

    # Estilos
    H1 = ParagraphStyle(
        "H1", fontName="Helvetica-Bold", fontSize=18,
        textColor=colors.HexColor(PRIMARY),
        spaceBefore=6, spaceAfter=10, leading=21
    )
    H2 = ParagraphStyle(
        "H2", fontName="Helvetica-Bold", fontSize=14,
        textColor=colors.HexColor(PRIMARY),
        spaceBefore=14, spaceAfter=8, leading=17
    )
    P = ParagraphStyle(
        "P", fontName="Helvetica", fontSize=11.5,
        leading=17, textColor=colors.HexColor(PRIMARY),
        spaceAfter=6
    )

    # Título de seção e parágrafo inicial (com o texto adicional do item 3)
    story.append(Paragraph("Visão rápida", H1))
    intro = (
        f"A SEDUC possui <b>{metrics['total_qtd']:,}</b> contratos ativos, somando "
        f"<b>{brl_fmt(metrics['total_valor'])}</b>. "
        f"Há <b>{brl_fmt(metrics['v30'])}</b> vencendo nos próximos <b>30 dias</b> "
        f"(<b>{metrics['q30']}</b> contratos), <b>{brl_fmt(metrics['v60'])}</b> em <b>60 dias</b> "
        f"(<b>{metrics['q60']}</b>) e <b>{brl_fmt(metrics['v90'])}</b> em <b>90 dias</b> "
        f"(<b>{metrics['q90']}</b>). "
        f"<br/><br/>"
        f"<i>Nota institucional:</i> esta é a primeira consolidação ampla dessa base — "
        f"não havia, anteriormente, um repositório único com esse nível de granularidade. "
        f"Além disso, não constam aqui contratações emergenciais e licitações correlatas, "
        f"pois a Subsecretaria de Gestão Corporativa optou por não dar prosseguimento a esse projeto."
    )
    story.append(Paragraph(intro, P))
    story.append(Spacer(1, 6))

    # Cards em tabela (visual compacto)
    cards = [
        ["Valor total ativo", brl_fmt(metrics["total_valor"])],
        ["Contratos ativos", f"{metrics['total_qtd']:,}".replace(",", ".")],
        ["≤30d", f"{brl_fmt(metrics['v30'])} · {metrics['q30']}"],
        ["≤60d", f"{brl_fmt(metrics['v60'])} · {metrics['q60']}"],
        ["≤90d", f"{brl_fmt(metrics['v90'])} · {metrics['q90']}"],
    ]
    data_cards = [["Indicador", "Valor"]] + cards
    story.append(make_table(data_cards, col_widths=[8*cm, 6*cm]))
    story.append(Spacer(1, 10))

    # Top 5 por Área e por Credor (lado a lado se couber)
    story.append(Paragraph("Top 5 por Área (valor)", H2))
    g_area = (df.groupby("assunto")["valor_num"].sum().sort_values(ascending=False).head(5).reset_index())
    data_area = [["Área", "Valor (R$)"]] + [[row["assunto"], brl_fmt(row["valor_num"])] for _,row in g_area.iterrows()]
    story.append(make_table(data_area, col_widths=[10*cm, 4*cm]))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Principais credores por valor (Top 5)", H2))
    g_cred = (df.groupby("credor")["valor_num"].sum().sort_values(ascending=False).head(5).reset_index())
    data_cred = [["Credor", "Valor (R$)"]] + [[row["credor"], brl_fmt(row["valor_num"])] for _,row in g_cred.iterrows()]
    story.append(make_table(data_cred, col_widths=[10*cm, 4*cm]))
    story.append(Spacer(1, 10))

    # Página de gráficos 1
    story.append(PageBreak())
    story.append(Paragraph("Gráficos executivos — Parte 1", H1))
    if os.path.exists(p_treemap): story.append(Image(p_treemap, width=17*cm, height=9.5*cm))
    story.append(Spacer(1, 10))
    if os.path.exists(p_heat): story.append(Image(p_heat, width=17*cm, height=7.5*cm))

    # Página de gráficos 2
    story.append(PageBreak())
    story.append(Paragraph("Gráficos executivos — Parte 2", H1))
    if os.path.exists(p_credo): story.append(Image(p_credo, width=17*cm, height=7.5*cm))
    story.append(Spacer(1, 6))
    if os.path.exists(p_ug90): story.append(Image(p_ug90, width=17*cm, height=7.5*cm))
    story.append(Spacer(1, 6))
    if os.path.exists(p_scatt): story.append(Image(p_scatt, width=17*cm, height=7.5*cm))

    # Prioridades (Top 15 por risco simples)
    story.append(PageBreak())
    story.append(Paragraph("Prioridades — Top 15 por risco simples (valor / tempo)", H1))

    if {"dias_faltantes", "valor_num"}.issubset(df.columns):
        base = df.copy()
        # manter só quem tem data p/ frente (prioridade de curto prazo)
        base = base[(base["dias_faltantes"].notna()) & (base["dias_faltantes"] >= 0)]

        if not base.empty:
            base = base.assign(
                score = base["valor_num"] / base["dias_faltantes"].clip(lower=1)
            ).sort_values("score", ascending=False)

            cols = ["n_contrato","ug","credor","escolas_atendidas",
                    "sei","valor_num","fim","dias_faltantes","pct_vig_consumida"]
            cols = [c for c in cols if c in base.columns]
            top = base[cols].head(15).copy()

            def fmt_date_or_dash(x):
                x = pd.to_datetime(x, errors="coerce")
                return "" if pd.isna(x) else x.strftime("%d/%m/%Y")

            header = ["Nº Contrato","UG","Credor","Escolas","SEI","Valor (R$)","Final da Vigência","Dias p/ vencer","% vig. consum."]
            data = [header]
            for _, r in top.iterrows():
                data.append([
                    str(r.get("n_contrato","—") if pd.notna(r.get("n_contrato")) else "—"),
                    str(r.get("ug","—") if pd.notna(r.get("ug")) else "—"),
                    str(r.get("credor","—") if pd.notna(r.get("credor")) else "—"),
                    ("" if pd.isna(r.get("escolas_atendidas")) else int(r["escolas_atendidas"])),
                    str(r.get("sei","—") if pd.notna(r.get("sei")) else "—"),
                    brl_fmt(r.get("valor_num")),
                    fmt_date_or_dash(r.get("fim")),
                    ("" if pd.isna(r.get("dias_faltantes")) else int(r["dias_faltantes"])),
                    ("" if pd.isna(r.get("pct_vig_consumida")) else f"{float(r['pct_vig_consumida'])*100:.1f}%"),
                ])

            story.append(make_table(
                data,
                col_widths=[2.6*cm, 3.2*cm, 5.6*cm, 1.6*cm, 3.0*cm, 3.2*cm, 3.0*cm, 2.6*cm, 2.8*cm],
                zebra=True
            ))
        else:
            story.append(Paragraph("Não há contratos com vencimento futuro para priorização.", P))

    # Rodapé informativo
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        '<font color="#6b7280">Nota: valores em reais. Heatmap e séries baseados na coluna <b>Final da Vigência</b>. '
        'Relatório gerado automaticamente a partir da base corrente.</font>', P))

    # Build
    doc.build(story, onFirstPage=pdf_header, onLaterPages=pdf_header)
    print(f"\n[OK] Relatório gerado: {out_pdf}\n")

# ---------- Run ----------
if __name__ == "__main__":
    build_pdf()
