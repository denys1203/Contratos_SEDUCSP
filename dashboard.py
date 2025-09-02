#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SEDUC — Otimização e antecipação dos contratos
Dashboard com KPI, análises executivas e Risco & Forecast (heurística + previsão executiva).
"""

import os
import re
import logging
from datetime import date
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, html, dcc, Input, Output, State, no_update

# ---------- Config ----------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SEDUC")

DEFAULT_CSV_PATH = "Dados CED 12.08.csv"

# Alturas fixas para conter “scroll infinito”
GRAPH_H = 360
TABLE_H = 280
GANTT_H = 380

px.defaults.template = "plotly_white"
px.defaults.height = GRAPH_H

# ---------- Forecasting libs (opcionais) ----------
try:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    _HAS_SM = True
except Exception:
    _HAS_SM = False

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
                    logger.info(f"[header] detectado na linha {i} (0-based) com encoding {enc}")
                    return i, enc, sep
    return 1, "utf-8-sig", ";"

def parse_brl_money(value):
    if pd.isna(value): return np.nan
    s = str(value).strip()
    if not s: return np.nan
    s = re.sub(r"[Rr]\$ ?", "", s).replace(".", "").replace(",", ".")
    try: return float(s)
    except ValueError: return np.nan

def to_date_flex(s):
    return pd.to_datetime(s, dayfirst=True, errors="coerce")

def strip_non_digits_left(s):
    if pd.isna(s): return s
    s = str(s); m = re.search(r"(\d.*)$", s)
    return m.group(1) if m else s

def format_brl(x):
    if pd.isna(x): return "—"
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def format_brl_compact(x):
    if x is None or (isinstance(x, float) and np.isnan(x)) or x == 0: return "R$ 0"
    neg = x < 0; ax = abs(float(x))
    if   ax >= 1e9: v, sfx = ax/1e9, "B"
    elif ax >= 1e6: v, sfx = ax/1e6, "M"
    elif ax >= 1e3: v, sfx = ax/1e3, "K"
    else: return ("- " if neg else "") + "R$ " + format_brl(ax)
    txt = f"{v:.1f}".replace(".", ",") + sfx
    return ("- " if neg else "") + f"R$ {txt}"

def categorize_days_left(d):
    if pd.isna(d): return "Sem data"
    d = int(d)
    if d <= 30:  return "Urgente (≤30)"
    if d <= 90:  return "Atenção (31–90)"
    if d <= 180: return "Planejamento (91–180)"
    return "Conforto (>180)"

# ---------- Carga & preparação ----------
def load_and_prepare(csv_path=DEFAULT_CSV_PATH):
    if not os.path.exists(csv_path):
        logger.error(f"Arquivo não encontrado: {csv_path}")
        print(f"❌ ERRO: Arquivo '{csv_path}' não encontrado!")
        print("   Certifique-se de que o arquivo está na raiz do projeto.")
        return None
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
        "Ptres": "ptres",
        "Programa": "programa",
        "Natureza": "natureza",
        "Código de processo SemPapel/ SEI": "sei",
        "Status do Contrato": "status",
        "Início da Vigência": "inicio",
        "Final da Vigência": "fim",
        "Qtde Dias Vencimento Vigência": "dias_vencer_informado",
        "Status da Prorrogação": "status_prorrogacao",
        "Valor do Contrato": "valor",
        "Credor": "credor",
        "CNPJ": "cnpj",
        "Data Originária": "data_originaria",
        "Meses em Andamento": "meses_andamento",
        "Documento do Contrato": "doc_contrato",
        "Resumo": "resumo",
        "Escolas Atendidas": "escolas_atendidas",
        "Justificativa": "justificativa",
    }
    existentes = {k: v for k, v in colmap.items() if k in df.columns}
    df = df.rename(columns=existentes)

    for c in ["id_contrato","id_assunto","processo","n_contrato","ptres","programa","sei",
              "cnpj","doc_contrato","credor","ug","natureza","status","status_prorrogacao",
              "assunto","resumo","justificativa"]:
        if c in df.columns:
            df[c] = df[c].astype("string").str.strip()

    for c in ["processo","ptres","programa"]:
        if c in df.columns:
            df[c+"_num"] = df[c].map(strip_non_digits_left)

    for c in ["inicio","fim","data_originaria"]:
        if c in df.columns:
            df[c] = to_date_flex(df[c])

    if "valor" in df.columns:
        df["valor_num"] = df["valor"].map(parse_brl_money).astype(float)

    if "escolas_atendidas" in df.columns:
        df["escolas_atendidas"] = (df["escolas_atendidas"].astype(str)
                                   .str.replace(r"\D","", regex=True))
        df["escolas_atendidas"] = pd.to_numeric(df["escolas_atendidas"], errors="coerce").astype("Int64")

    if "meses_andamento" in df.columns:
        df["meses_andamento"] = pd.to_numeric(df["meses_andamento"].astype(str).str.replace(",", "."), errors="coerce")
    if "dias_vencer_informado" in df.columns:
        df["dias_vencer_informado"] = pd.to_numeric(df["dias_vencer_informado"], errors="coerce")

    today = pd.Timestamp(date.today())
    if {"inicio","fim"}.issubset(df.columns):
        df["vigencia_dias"]  = (df["fim"] - df["inicio"]).dt.days
        df["dias_faltantes"] = (df["fim"] - today).dt.days
        df["dias_consumidos"] = (today - df["inicio"]).dt.days
        df["pct_vig_consumida"] = (df["dias_consumidos"] / df["vigencia_dias"]).replace([np.inf, -np.inf], np.nan)
        df.loc[df["dias_faltantes"] > 3650,  "dias_faltantes"] = np.nan
        df.loc[df["dias_faltantes"] < -3650, "dias_faltantes"] = np.nan
        df["_period_fim"] = df["fim"].dt.to_period("M")
        df["ano_fim"] = df["fim"].dt.year
        df["mes_fim"] = df["fim"].dt.month
        df["mes_label"] = df["mes_fim"].map({1:"Jan",2:"Fev",3:"Mar",4:"Abr",5:"Mai",6:"Jun",7:"Jul",8:"Ago",9:"Set",10:"Out",11:"Nov",12:"Dez"})
        df["faixa_prazo"] = df["dias_faltantes"].map(categorize_days_left)

    if {"valor_num","vigencia_dias"}.issubset(df.columns):
        safe_vig = df["vigencia_dias"].replace(0, np.nan)
        df["burn_rate_dia"] = df["valor_num"] / safe_vig
        df["burn_rate_mes"] = df["burn_rate_dia"] * 30.44
        df["valor_restante_teorico"] = df["burn_rate_dia"] * df["dias_faltantes"]

    df["flag_data_invalida"] = (df["inicio"] > df["fim"]) if {"inicio","fim"}.issubset(df.columns) else False
    if {"dias_faltantes","dias_vencer_informado"}.issubset(df.columns):
        df["flag_dias_inconsistente"] = (df["dias_vencer_informado"] != df["dias_faltantes"])
    else:
        df["flag_dias_inconsistente"] = False

    df["is_emergencial"] = False
    if "natureza" in df.columns:
        df.loc[df["natureza"].str.contains("EMERGENC", case=False, na=False), "is_emergencial"] = True
    if "assunto" in df.columns:
        df.loc[df["assunto"].str.contains("EMERGENC", case=False, na=False), "is_emergencial"] = True

    if {"inicio","data_originaria"}.issubset(df.columns):
        df["lead_proc_dias"] = (df["inicio"] - df["data_originaria"]).dt.days

    if "fim" in df.columns and df["fim"].dtype != "datetime64[ns]":
        df["fim"] = pd.to_datetime(df["fim"], errors="coerce")

    logger.info(f"Base preparada: {len(df)} linhas.")
    return df

def compute_prob_prorrogacao(df: pd.DataFrame) -> pd.Series:
    n = len(df); base = np.full(n, 0.50, dtype=float)
    assunto_txt = df.get("assunto"); valor = df.get("valor_num"); escolas = df.get("escolas_atendidas")
    vig_dias = df.get("vigencia_dias"); dias_falt = df.get("dias_faltantes"); pct_cons = df.get("pct_vig_consumida")

    boost_area = np.zeros(n)
    if assunto_txt is not None:
        patt = re.compile(r"(aliment|merend|limpez|transp|manuten|seguran|vigil|higien|cozin)", flags=re.IGNORECASE)
        boost_area = assunto_txt.fillna("").str.contains(patt).astype(int) * 0.25
    boost_val = np.zeros(n)
    if valor is not None and valor.notna().any():
        p75v = np.nanpercentile(valor, 75); boost_val = (valor >= p75v).astype(int) * 0.15
    boost_esc = np.zeros(n)
    if escolas is not None and escolas.notna().any():
        p75e = np.nanpercentile(escolas.astype("float"), 75); boost_esc = (escolas.astype("float") >= p75e).astype(int) * 0.10
    pen_vig_curta = np.zeros(n)
    if vig_dias is not None:
        pen_vig_curta = (vig_dias.fillna(0) <= 180).astype(int) * (-0.15)
    pen_tarde = np.zeros(n)
    if (pct_cons is not None) and (dias_falt is not None):
        pen_tarde = ((pct_cons.fillna(0) >= 0.95) & (dias_falt.fillna(999) <= 15)).astype(int) * (-0.10)

    return pd.Series(np.clip(base + boost_area + boost_val + boost_esc + pen_vig_curta + pen_tarde, 0.05, 0.95), index=df.index)

def kpis_from_df(dfg: pd.DataFrame):
    if dfg is None or len(dfg) == 0 or "valor_num" not in dfg:
        return dict(total_valor=0, total_qtd=0, v_30=0, q_30=0, v_60=0, q_60=0, v_90=0, q_90=0,
                    dias_medios_pond=np.nan, escolas_total=0)
    vtotal = dfg["valor_num"].sum(min_count=1); qtd = len(dfg)
    def soma_filtro(dias_max):
        mask = (dfg["dias_faltantes"] <= dias_max) & (dfg["dias_faltantes"] >= 0)
        return dfg.loc[mask, "valor_num"].sum(min_count=1), int(mask.sum())
    v30, q30 = soma_filtro(30); v60, q60 = soma_filtro(60); v90, q90 = soma_filtro(90)
    dias_medios_pond = np.average(dfg["dias_faltantes"].fillna(0), weights=dfg["valor_num"].fillna(0)) if vtotal else np.nan
    escolas_total = dfg["escolas_atendidas"].fillna(0).sum() if "escolas_atendidas" in dfg else 0
    return dict(total_valor=vtotal, total_qtd=qtd, v_30=v30, q_30=q30, v_60=v60, q_60=q60, v_90=v90, q_90=q90,
                dias_medios_pond=dias_medios_pond, escolas_total=int(escolas_total))

def prever_valor_renovacao(df):
    try:
        from sklearn.compose import ColumnTransformer
        from sklearn.preprocessing import OneHotEncoder, StandardScaler
        from sklearn.pipeline import Pipeline
        from sklearn.linear_model import Ridge
    except Exception:
        return None, pd.DataFrame()

    d = df.dropna(subset=["valor_num", "fim"]).copy()
    if d.empty: return None, pd.DataFrame()
    d["mes_fim"] = pd.to_datetime(d["fim"]).dt.to_period("M").astype(str)
    d["is_emergencial"] = d.get("is_emergencial", False).astype(int)
    d["escolas_atendidas"] = pd.to_numeric(d.get("escolas_atendidas"), errors="coerce")
    d["vigencia_dias"] = pd.to_numeric(d.get("vigencia_dias"), errors="coerce")

    feats_cat = ["ug","assunto","credor","natureza","mes_fim"]
    feats_num = ["vigencia_dias","escolas_atendidas","is_emergencial"]
    feats = feats_cat + feats_num

    d["y"] = np.log1p(d["valor_num"])
    d = d.sort_values("fim")
    split = int(len(d)*0.8) if len(d) >= 10 else len(d)
    X_train, y_train = d[feats].iloc[:split], d["y"].iloc[:split]
    X_full = d[feats]

    pre = ColumnTransformer([
        ("num", StandardScaler(), feats_num),
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=10), feats_cat),
    ], remainder="drop")
    model = Pipeline([("pre", pre), ("ridge", Ridge(alpha=1.0))]).fit(X_train, y_train)

    yhat = model.predict(X_full)
    resid = (y_train - model.predict(X_train))
    sigma = float(resid.std()) if len(resid) else 0.0

    p50 = np.expm1(yhat)
    p20 = np.expm1(yhat - 1.28*sigma)
    p80 = np.expm1(yhat + 1.28*sigma)

    pred = d[["id_contrato","fim"]].copy()
    pred["valor_prev_p50"] = p50
    pred["valor_prev_p20"] = p20
    pred["valor_prev_p80"] = p80
    return model, pred

# ---------- Dash ----------
class DashboardSEDUC:

    def __init__(self, csv_path=DEFAULT_CSV_PATH):
        self.csv_path = csv_path
        self.df = load_and_prepare(csv_path)
        
        # Verificação do CSV
        if self.df is not None:
            logger.info("Colunas finais: %s", list(self.df.columns))
            logger.info("Registros: %d | valor_num>0: %d", len(self.df), int((self.df.get("valor_num", 0) > 0).sum()))
        
        self.colors = {
            'primary': '#1f2937','secondary': '#4b5563','accent': '#2563eb',
            'success': '#16a34a','warning': '#d97706','danger':  '#dc2626',
            'light':   '#f3f4f6','white':   '#ffffff',
        }

    def kpi_card(self, title, value, color=None, subtitle=None):
        return html.Div([
            html.Div(value, style={'fontSize': '1.6rem', 'fontWeight': '700',
                                   'color': color or self.colors['primary'], 'textAlign': 'center'}),
            html.Div(title, style={'color': self.colors['secondary'], 'textAlign': 'center', 'fontSize':'0.92rem'}),
            html.Div(subtitle or "", style={'color': self.colors['secondary'], 'textAlign': 'center', 'fontSize':'0.86rem', 'marginTop':'2px'})
        ], style={'padding': '16px', 'backgroundColor': self.colors['light'], 'borderRadius': '12px'})

    def filtros_bar(self, df):
        def opts(col):
            if col in df:
                vals = sorted([v for v in df[col].dropna().unique() if str(v).strip() != ""])
                return [{'label': v, 'value': v} for v in vals]
            return []
        return html.Div([
            html.Div([html.Label("UG"), dcc.Dropdown(opts("ug"), id="f-ug", multi=True, placeholder="Todas", persistence=True, persistence_type="session")],
                     style={'flex':'1','minWidth':'200px','marginRight':'8px'}),
            html.Div([html.Label("Área"), dcc.Dropdown(opts("assunto"), id="f-area", multi=True, placeholder="Todas", persistence=True, persistence_type="session")],
                     style={'flex':'1','minWidth':'260px','marginRight':'8px'}),
            html.Div([html.Label("Processo"), dcc.Dropdown(opts("processo"), id="f-processo", multi=True, placeholder="Todos", persistence=True, persistence_type="session")],
                     style={'flex':'1','minWidth':'240px'}),
        ], style={'display':'flex','flexWrap':'wrap','gap':'6px','margin':'6px 0 12px'})

    def _json_safe(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.drop(columns=["_period_fim"], errors="ignore").copy()

    def apply_filters(self, df, ug, area, processo):
        dfg = df.copy()
        def apply_multi(col, vals):
            nonlocal dfg
            if vals and col in dfg:
                dfg = dfg[dfg[col].isin(vals)]
            return dfg
        dfg = apply_multi("ug", ug)
        dfg = apply_multi("assunto", area)
        dfg = apply_multi("processo", processo)
        return dfg

    # ---------- Top 5 tabelas ----------
    def _top_tables(self, df):
        area_fig = go.Figure(); cred_fig = go.Figure()

        if {"assunto","valor_num"}.issubset(df.columns) and len(df):
            g = (df.groupby("assunto")["valor_num"].sum()
                   .sort_values(ascending=False).head(5).reset_index())
            g["Valor"] = g["valor_num"].map(format_brl_compact)
            g = g.rename(columns={"assunto":"Área"}).drop(columns=["valor_num"])
            area_fig = go.Figure(data=[go.Table(
                header=dict(values=list(g.columns), fill_color='#e5e7eb', align='left'),
                cells=dict(values=[g[c] for c in g.columns], align='left')
            )])
        area_fig.update_layout(height=TABLE_H, margin=dict(l=0,r=0,t=24,b=0))

        if {"credor","valor_num"}.issubset(df.columns) and len(df):
            c = (df.groupby("credor")["valor_num"].sum()
                   .sort_values(ascending=False).head(5).reset_index())
            c["Valor"] = c["valor_num"].map(format_brl_compact)
            c = c.rename(columns={"credor":"Credor"}).drop(columns=["valor_num"])
            cred_fig = go.Figure(data=[go.Table(
                header=dict(values=list(c.columns), fill_color='#e5e7eb', align='left'),
                cells=dict(values=[c[col] for col in c.columns], align='left')
            )])
        cred_fig.update_layout(height=TABLE_H, margin=dict(l=0,r=0,t=24,b=0))

        grid12 = {'display':'grid','gridTemplateColumns':'1fr 1fr','gap':'12px','alignItems':'start','margin':'6px 0 8px'}
        return html.Div([
            html.Div([html.H4("Top 5 Áreas por valor", style={'margin':'8px 0 6px','color': self.colors['primary']}),
                      dcc.Graph(figure=area_fig, style={'height': f'{TABLE_H}px'})]),
            html.Div([html.H4("Top 5 Credores por valor", style={'margin':'8px 0 6px','color': self.colors['primary']}),
                      dcc.Graph(figure=cred_fig, style={'height': f'{TABLE_H}px'})]),
        ], style=grid12)

    # ---------- Execução (Diagnóstico) ----------
    def _view_diagnostico(self, df):
        today = pd.Timestamp(date.today())
        df = df.copy()
        df["fim"] = pd.to_datetime(df["fim"], errors="coerce")
        df["_period_fim"] = df["fim"].dt.to_period("M")

        k = kpis_from_df(df)
        kpi_grid = html.Div([
            self.kpi_card("Valor total ativo", f"R$ {format_brl(k['total_valor'])}", self.colors['accent']),
            self.kpi_card("Contratos ativos", f"{k['total_qtd']:,}".replace(",", ".")),
            self.kpi_card("A vencer ≤30d", f"R$ {format_brl(k['v_30'])} · {k['q_30']}"),
            self.kpi_card("A vencer ≤60d", f"R$ {format_brl(k['v_60'])} · {k['q_60']}"),
            self.kpi_card("A vencer ≤90d", f"R$ {format_brl(k['v_90'])} · {k['q_90']}"),
            self.kpi_card("Dias médios p/ vencer (pond.)", f"{k['dias_medios_pond']:.0f}" if not pd.isna(k['dias_medios_pond']) else "—"),
        ], style={'display':'grid','gridTemplateColumns':'repeat(3, 1fr)','gap':'12px','marginBottom':'10px'})

        top_tables = self._top_tables(df)

        fig_heat = go.Figure()
        if {"_period_fim","valor_num"}.issubset(df.columns):
            s = df.dropna(subset=["_period_fim"]).groupby("_period_fim")["valor_num"].sum()
            if len(s):
                idx_full = pd.period_range(s.index.min(), s.index.max(), freq="M")
                s = s.reindex(idx_full, fill_value=0)
                p_today = pd.Period(today, freq="M")
                sel_idx = idx_full[(idx_full >= p_today-12) & (idx_full <= p_today+24)]
                cal = s.reindex(sel_idx).reset_index()
                cal["ano"] = cal["index"].dt.year
                cal["mes_lab"] = cal["index"].dt.strftime("%b").str.title()
                fig_heat = px.density_heatmap(cal, x="mes_lab", y="ano", z="valor_num", color_continuous_scale="Blues",
                                              title="Vencimentos por mês (valor total)")
                fig_heat.update_traces(hovertemplate="R$ %{z:,.0f}<extra></extra>")
                fig_heat.update_layout(xaxis_title="", yaxis_title="")
        fig_heat.update_layout(height=GRAPH_H)

        fig_ug = go.Figure()
        if {"ug","dias_faltantes","valor_num"}.issubset(df.columns):
            m = (df["dias_faltantes"] >= 0) & (df["dias_faltantes"] <= 90)
            ug90 = df.loc[m].groupby("ug")["valor_num"].sum().sort_values(ascending=False).head(15).reset_index()
            if len(ug90):
                fig_ug = px.bar(ug90, x="ug", y="valor_num", title="Valor a vencer (≤90 dias) por UG (Top 15)")
                fig_ug.update_layout(xaxis_title="UG", yaxis_title="Valor (R$)")
        fig_ug.update_layout(height=GRAPH_H)

        fig_cred = go.Figure()
        if {"credor","valor_num"}.issubset(df.columns):
            cr = df.groupby("credor")["valor_num"].sum().sort_values(ascending=False).head(15).reset_index()
            if len(cr):
                fig_cred = px.bar(cr, x="credor", y="valor_num", title="Credores por valor (Top 15)")
                fig_cred.update_layout(xaxis_title="Credor", yaxis_title="Valor (R$)")
        fig_cred.update_layout(height=GRAPH_H)

        fig_tree = go.Figure()
        if {"assunto","valor_num"}.issubset(df.columns):
            tree = df.groupby(["assunto"])["valor_num"].sum().reset_index()
            if len(tree):
                fig_tree = px.treemap(tree, path=["assunto"], values="valor_num", title="Distribuição por Área (Assunto Planejado)")
        fig_tree.update_layout(height=GRAPH_H)

        fig_scatter = go.Figure()
        if {"dias_faltantes","escolas_atendidas","valor_num","faixa_prazo"}.issubset(df.columns):
            sc = df.dropna(subset=["dias_faltantes"]).copy()
            sc = sc[(sc["dias_faltantes"] >= 0) & (sc["dias_faltantes"] <= 365*5)]
            if len(sc):
                fig_scatter = px.scatter(sc, x="dias_faltantes", y="escolas_atendidas", size="valor_num",
                                         color="faixa_prazo", title="Urgência × Impacto",
                                         labels={"dias_faltantes":"Dias p/ vencer", "escolas_atendidas":"Escolas"})
                fig_scatter.update_layout(legend_title_text="Prazo", xaxis_range=[-5, 365*4])
        fig_scatter.update_layout(height=GRAPH_H)

        fig_gantt = go.Figure()
        if {"n_contrato","ug","inicio","fim"}.issubset(df.columns):
            g = df.dropna(subset=["inicio","fim"]).sort_values("fim").head(20).copy()
            if len(g):
                fig_gantt = px.timeline(g, x_start="inicio", x_end="fim", y="ug", color="ug",
                                        hover_data=["n_contrato"], title="Linha do tempo (Top 20 por fim mais próximo)")
                fig_gantt.update_layout(showlegend=False)
        fig_gantt.update_layout(height=GANTT_H)

        cols = ["n_contrato","ug","credor","valor_num","fim","dias_faltantes","pct_vig_consumida","escolas_atendidas","sei","lead_proc_dias"]
        cols = [c for c in cols if c in df.columns]
        if len(df):
            top = (df.assign(score=np.where(df["dias_faltantes"].notna(),
                                            df["valor_num"] / df["dias_faltantes"].clip(lower=1), 0))
                     .sort_values("score", ascending=False))[cols].head(20).copy()
        else:
            top = pd.DataFrame(columns=cols)
        if "valor_num" in top:
            top["Valor (R$)"] = top["valor_num"].map(format_brl); top = top.drop(columns=["valor_num"])
        if "fim" in top:
            top["Final da Vigência"] = pd.to_datetime(top["fim"]).dt.strftime("%d/%m/%Y"); top = top.drop(columns=["fim"])
        if "dias_faltantes" in top:
            top["Dias p/ vencer"] = top["dias_faltantes"]; top = top.drop(columns=["dias_faltantes"])
        if "pct_vig_consumida" in top:
            top["% vigência consumida"] = (top["pct_vig_consumida"]*100).round(1); top = top.drop(columns=["pct_vig_consumida"])
        rename = {"n_contrato":"Nº Contrato","ug":"UG","credor":"Credor","escolas_atendidas":"Escolas","sei":"SEI","lead_proc_dias":"Lead time proc. (dias)"}
        top = top.rename(columns={k:v for k,v in rename.items() if k in top.columns})
        table_fig = go.Figure(data=[go.Table(
            header=dict(values=list(top.columns), fill_color='#e5e7eb', align='left'),
            cells=dict(values=[top[c] for c in top.columns], align='left')
        )]) if len(top) else go.Figure()
        table_fig.update_layout(height=TABLE_H)

        grid12 = {'display':'grid','gridTemplateColumns':'1fr 1fr','gap':'12px','alignItems':'start'}
        figs_row1 = html.Div([
            html.Div(dcc.Graph(figure=fig_heat,   style={'height': f'{GRAPH_H}px'})),
            html.Div(dcc.Graph(figure=fig_ug,     style={'height': f'{GRAPH_H}px'})),
        ], style=grid12)
        figs_row2 = html.Div([
            html.Div(dcc.Graph(figure=fig_cred,   style={'height': f'{GRAPH_H}px'})),
            html.Div(dcc.Graph(figure=fig_tree,   style={'height': f'{GRAPH_H}px'})),
        ], style=grid12)
        figs_row3 = html.Div([
            html.Div(dcc.Graph(figure=fig_scatter,style={'height': f'{GRAPH_H}px'})),
            html.Div(dcc.Graph(figure=fig_gantt,  style={'height': f'{GANTT_H}px'})),
        ], style=grid12)

        tabela = html.Div([
            html.H4("Prioridades (Top 20 por risco simples: valor/tempo)", style={'marginTop':'12px','color': self.colors['primary']}),
            dcc.Graph(figure=table_fig, style={'height': f'{TABLE_H}px'})
        ])

        return html.Div([kpi_grid, top_tables, figs_row1, figs_row2, figs_row3, tabela])

    # ---------- Risco & Forecast ----------
    def _render_forecasting(self, df, prop_lift_pp):
        if df is None or len(df)==0:
            return html.Div([html.H3("Risco & Forecast — Sem dados suficientes", style={'color': self.colors['primary']})])

        df = df.copy()
        df["prob_prorroga"] = compute_prob_prorrogacao(df)
        lift = (prop_lift_pp or 0) / 100.0
        df["prob_prorroga_adj"] = np.clip(df["prob_prorroga"] + lift, 0.0, 0.99)

        def soma_janela(dias_max):
            m = (df["dias_faltantes"] >= 0) & (df["dias_faltantes"] <= dias_max)
            bruto = df.loc[m, "valor_num"].sum(min_count=1)
            ajust = (df.loc[m, "valor_num"] * (1 - df.loc[m, "prob_prorroga_adj"])).sum(min_count=1)
            return bruto, ajust, int(m.sum())

        v90_b, v90_a, q90   = soma_janela(90)
        v180_b, v180_a, q180 = soma_janela(180)
        v365_b, v365_a, q365 = soma_janela(365)

        cards = html.Div([
            self.kpi_card("≤90d (bruto → ajustado)",  f"{format_brl_compact(v90_b)} → {format_brl_compact(v90_a)} · {q90}",  self.colors['primary']),
            self.kpi_card("≤180d (bruto → ajustado)", f"{format_brl_compact(v180_b)} → {format_brl_compact(v180_a)} · {q180}", self.colors['primary']),
            self.kpi_card("≤12m (bruto → ajustado)",  f"{format_brl_compact(v365_b)} → {format_brl_compact(v365_a)} · {q365}", self.colors['primary']),
            self.kpi_card("Propensão média à prorrogação", f"{df['prob_prorroga_adj'].mean()*100:,.1f}%".replace(",", ".")),
        ], style={'display':'grid','gridTemplateColumns':'repeat(4, 1fr)','gap':'12px','marginBottom':'12px'})

        df["fim"] = pd.to_datetime(df["fim"], errors="coerce")
        df["_period_fim"] = df["fim"].dt.to_period("M")
        s_val = (df.dropna(subset=["_period_fim"]).groupby("_period_fim")["valor_num"].sum().sort_index())
        s_cnt = (df.dropna(subset=["_period_fim"]).groupby("_period_fim")["id_contrato"].count().sort_index())

        def make_continuous(s):
            if len(s)==0: return s
            rng = pd.period_range(s.index.min(), s.index.max(), freq="M")
            return s.reindex(rng, fill_value=0).to_timestamp()

        val_ts = make_continuous(s_val)
        cnt_ts = make_continuous(s_cnt)
        horizon = 12

        def fit_forecast(ts):
            if len(ts) < 18 or not _HAS_SM:
                ma = ts.rolling(6, min_periods=1).mean()
                last = ts.shift(12) if len(ts) >= 12 else None
                base = ma.combine(last, np.nanmean, fill_value=0) if last is not None else ma
                f_idx = pd.date_range(ts.index.max() + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
                f_val = pd.Series(base.iloc[-1] if len(base) else 0.0, index=f_idx)
                resid = (ts - ma).dropna()
                sigma = resid[-12:].std() if len(resid) else 0
                lo = f_val - 1.28*sigma; hi = f_val + 1.28*sigma
                return f_val, lo, hi
            model = ExponentialSmoothing(ts, trend="add", seasonal="add", seasonal_periods=12, initialization_method="estimated")
            fit = model.fit(optimized=True)
            f = fit.forecast(horizon); sigma = pd.Series(fit.resid).std()
            lo = f - 1.28*sigma; hi = f + 1.28*sigma
            return f, lo, hi

        f_val, lo_val, hi_val = fit_forecast(val_ts)
        f_cnt, lo_cnt, hi_cnt = fit_forecast(cnt_ts)

        def fig_line(ts, f, lo, hi, title, ytitle):
            fig = go.Figure()
            if len(ts):
                fig.add_trace(go.Scatter(x=ts.index, y=ts.values, mode="lines", name="Histórico", line=dict(width=2)))
            if len(f):
                fig.add_trace(go.Scatter(x=f.index, y=f.values, mode="lines", name="Forecast", line=dict(width=3)))
                if len(lo) and len(hi):
                    fig.add_trace(go.Scatter(x=list(f.index)+list(f.index[::-1]),
                                             y=list(hi.values)+list(lo.values[::-1]),
                                             fill="toself", name="IC ~80%", line=dict(width=0)))
            fig.update_layout(title=title, yaxis_title=ytitle, xaxis_title="", showlegend=True, height=GRAPH_H)
            return fig

        fig_val = fig_line(val_ts, f_val, lo_val, hi_val, "Forecast de valor a vencer por mês", "Valor (R$)")
        fig_cnt = fig_line(cnt_ts, f_cnt, lo_cnt, hi_cnt, "Forecast de nº de contratos a vencer por mês", "Contratos")

        model_r, pred_r = prever_valor_renovacao(df)
        fan = go.Figure()
        if not pred_r.empty:
            pred_r = pred_r.copy()
            pred_r["period"] = pd.to_datetime(pred_r["fim"]).dt.to_period("M").dt.to_timestamp()
            p50 = pred_r.groupby("period")["valor_prev_p50"].sum()
            p20 = pred_r.groupby("period")["valor_prev_p20"].sum()
            p80 = pred_r.groupby("period")["valor_prev_p80"].sum()
            idx = sorted(p50.index)
            if len(idx):
                fan.add_trace(go.Scatter(x=idx, y=p50.loc[idx], name="Renovação prevista (P50)", mode="lines"))
                fan.add_trace(go.Scatter(x=list(idx)+list(idx[::-1]),
                                         y=list(p80.loc[idx])+list(p20.loc[idx][::-1]),
                                         fill="toself", name="Faixa P20–P80", line=dict(width=0)))
        fan.update_layout(title="Valor de renovação previsto por mês (P50 com faixa P20–P80)",
                          yaxis_title="Valor (R$)", xaxis_title="", height=GRAPH_H)

        wl = go.Figure()
        if {"ug","dias_faltantes","valor_num"}.issubset(df.columns):
            m = (df["dias_faltantes"] >= 0) & (df["dias_faltantes"] <= 90)
            work = df.loc[m].groupby("ug")["valor_num"].sum().sort_values(ascending=False).head(15).reset_index()
            if len(work):
                wl = px.bar(work, x="ug", y="valor_num", title="Carga prevista (≤90 dias) por UG")
                wl.update_layout(xaxis_title="UG", yaxis_title="Valor (R$)")
        wl.update_layout(height=GRAPH_H)

        grid12 = {'display':'grid','gridTemplateColumns':'1fr 1fr','gap':'12px','alignItems':'start'}
        figs_row1 = html.Div([
            html.Div(dcc.Graph(figure=fig_val, style={'height': f'{GRAPH_H}px'})),
            html.Div(dcc.Graph(figure=fig_cnt, style={'height': f'{GRAPH_H}px'})),
        ], style=grid12)
        fan_wrap = html.Div([
            html.H4("Previsão de valor de renovação (regressão simples)", style={'marginTop':'8px','color': self.colors['primary']}),
            dcc.Graph(figure=fan, style={'height': f'{GRAPH_H}px'})
        ])
        workload = html.Div([
            html.H4("Carga de trabalho prevista", style={'marginTop':'12px','color': self.colors['primary']}),
            dcc.Graph(figure=wl, style={'height': f'{GRAPH_H}px'})
        ])

        return html.Div([cards, figs_row1, fan_wrap, workload])

    def criar_dashboard(self):
        self.app = Dash(__name__, suppress_callback_exceptions=True)
        
        # >>> ADIÇÃO: título da aba
        self.app.title = "SEDUC | Contratos — Risco & Forecast"
        
        # >>> ADIÇÃO: metatags para WhatsApp/LinkedIn/Twitter
        public_base = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")
        og_image = (public_base + "/assets/og-image.png") if public_base else "/assets/og-image.png"
        og_url = public_base if public_base else ""
        
        desc = ("Valores, vencimentos, principais credores e previsões de renovação/risco. "
                "Subsecretaria optou por nao continuar, feito por Denys Santos.")
        
        self.app.index_string = f"""<!DOCTYPE html>
<html>
  <head>
    <meta charset="utf-8"/>
    <title>{{%title%}}</title>
    <meta name="viewport" content="width=device-width, initial-scale=1"/>
    <meta name="theme-color" content="#2563eb"/>

    <!-- Descrição curta (aparece em alguns apps) -->
    <meta name="description" content="{desc}"/>

    <!-- Open Graph (WhatsApp/LinkedIn/Facebook) -->
    <meta property="og:type" content="website"/>
    <meta property="og:site_name" content="SEDUC — Contratos"/>
    <meta property="og:title" content="SEDUC | Contratos — Risco & Forecast"/>
    <meta property="og:description" content="{desc}"/>
    <meta property="og:image" content="{og_image}"/>
    <meta property="og:image:width" content="1200"/>
    <meta property="og:image:height" content="630"/>
    <meta property="og:url" content="{og_url}"/>

    <!-- Twitter -->
    <meta name="twitter:card" content="summary_large_image"/>
    <meta name="twitter:title" content="SEDUC | Contratos — Risco & Forecast"/>
    <meta name="twitter:description" content="{desc}"/>
    <meta name="twitter:image" content="{og_image}"/>

    <!-- Favicon -->
    <link rel="icon" type="image/png" href="/assets/favicon.png"/>

    {{%favicon%}}
    {{%css%}}
    
    <script>
(function(){{
  try{{
    const url = new URL(window.location.href);
    const qpUid = url.searchParams.get('uid');
    const stored = localStorage.getItem('seduc_uid');
    const uid = qpUid || stored || (Math.random().toString(36).slice(2) + Date.now().toString(36));
    if (!stored) localStorage.setItem('seduc_uid', uid);

    navigator.sendBeacon && navigator.sendBeacon('/__track', new Blob([JSON.stringify({{
      uid,
      href: location.href,
      ref: document.referrer || '',
      ua: navigator.userAgent || '',
      lang: navigator.language || '',
      tz: (Intl.DateTimeFormat().resolvedOptions().timeZone || ''),
      screen: (screen.width + 'x' + screen.height)
    }})], {{type: 'application/json'}})) ||
    fetch('/__track', {{
      method: 'POST',
      headers: {{'Content-Type':'application/json'}},
      keepalive: true,
      body: JSON.stringify({{
        uid,
        href: location.href,
        ref: document.referrer || '',
        ua: navigator.userAgent || '',
        lang: navigator.language || '',
        tz: (Intl.DateTimeFormat().resolvedOptions().timeZone || ''),
        screen: (screen.width + 'x' + screen.height)
      }})
    }});
  }} catch(e){{}}
}})();
</script>
  </head>
  <body>
    {{%app_entry%}}
    <footer>
      {{%config%}}
      {{%scripts%}}
      {{%renderer%}}
    </footer>
  </body>
        </html>"""
        
        # ===== Tracking de visitas (local, CSV) =====
        from flask import request, Response, abort
        import csv

        server = self.app.server
        os.makedirs("logs", exist_ok=True)
        _VISITS_CSV = os.path.join("logs", "visits.csv")
        _VISIT_FIELDS = ["ts_utc","ip","uid","href","ref","lang","tz","screen","ua"]

        @server.post("/__track")
        def __track():
            try:
                data = request.get_json(force=True, silent=True) or {}
                # IP real atrás do Cloudflare Tunnel
                ip = (request.headers.get("CF-Connecting-IP")
                      or request.headers.get("X-Forwarded-For")
                      or request.remote_addr or "")
                ts = pd.Timestamp.utcnow().tz_localize("UTC").isoformat()

                row = {
                    "ts_utc": ts,
                    "ip": str(ip),
                    "uid": str(data.get("uid",""))[:120],
                    "href": str(data.get("href",""))[:1024],
                    "ref": str(data.get("ref",""))[:512],
                    "lang": str(data.get("lang",""))[:32],
                    "tz": str(data.get("tz",""))[:64],
                    "screen": str(data.get("screen",""))[:32],
                    "ua": str(data.get("ua",""))[:512]
                }
                write_header = not os.path.exists(_VISITS_CSV)
                with open(_VISITS_CSV, "a", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=_VISIT_FIELDS)
                    if write_header:
                        w.writeheader()
                    w.writerow(row)
                return ("", 204)
            except Exception:
                return ("", 204)

        # Página simples de admin (protege com token)
        @server.get("/admin/visits")
        def __visits_admin():
            token_required = os.getenv("ADMIN_TOKEN", "")
            if token_required and request.args.get("token") != token_required:
                return abort(403)

            if not os.path.exists(_VISITS_CSV):
                return Response("<h3 style='font-family:Arial'>Sem registros ainda.</h3>", mimetype="text/html")

            rows = []
            with open(_VISITS_CSV, encoding="utf-8") as f:
                rows = list(csv.DictReader(f))

            # Mostra mais recentes primeiro
            rows = rows[::-1]
            def td(x): return (x or "").replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
            head = "".join(f"<th>{h}</th>" for h in ["#"] + _VISIT_FIELDS)
            body = "".join(
                f"<tr><td>{i+1}</td>" + "".join(f"<td>{td(r.get(c,''))}</td>" for c in _VISIT_FIELDS) + "</tr>"
                for i, r in enumerate(rows)
            )
            html = f"""
            <html><head><meta charset="utf-8">
            <title>Visitas</title>
            <style>
              body{{font-family:Arial, sans-serif; max-width:1300px; margin:24px auto;}}
              table{{border-collapse:collapse; width:100%}}
              th,td{{border:1px solid #e5e7eb; padding:6px 8px; font-size:13px; text-align:left}}
              th{{background:#f3f4f6}}
              .muted{{color:#6b7280}}
            </style></head>
            <body>
              <h2>Visitas <span class="muted">(total {len(rows)})</span></h2>
              <p class="muted">Dica: compartilhe links com <code>?uid=nome_da_pessoa</code> para identificar quem abriu.</p>
              <table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>
            </body></html>
            """
            return Response(html, mimetype="text/html")
        # ===== /tracking =====
        
        tab_base = {'padding':'12px 18px','fontWeight':'600','border':'none','backgroundColor':self.colors['white'],
                    'color': self.colors['primary'], 'borderRight':'1px solid #e5e7eb','borderBottom':'3px solid transparent'}
        tab_selected = {**tab_base, 'borderBottom': f'3px solid {self.colors["accent"]}'}
        sub_tab_base = {'padding':'8px 14px','fontWeight':'600','border':'1px solid #e5e7eb','borderBottom':'2px solid transparent',
                        'backgroundColor': self.colors['white'],'marginRight':'6px','borderRadius':'8px 8px 0 0','color': self.colors['primary']}
        sub_tab_selected = {**sub_tab_base, 'borderBottom': f'3px solid {self.colors["accent"]}'}

        self.app.layout = html.Div(style={'maxWidth':'1280px','margin':'0 auto','padding':'0 16px 32px','fontFamily':'Arial, sans-serif'}, children=[
            html.Div(style={'padding':'24px 0 8px','borderBottom': f'4px solid {self.colors["accent"]}'}, children=[
                html.Div(style={'display':'flex','justifyContent':'space-between','alignItems':'center'}, children=[
                    html.H1("Contratos", style={'color': self.colors['primary'], 'margin':0, 'fontSize':'2.1em', 'fontWeight':'bold'}),
                ])
            ]),
            dcc.Tabs(id='tabs-main', value='contratos', persistence=True, persistence_type='local',
                     style={'borderBottom':'1px solid #e5e7eb','margin':'12px 0 16px'},
                     children=[dcc.Tab(label='Contratos', value='contratos', style=tab_base, selected_style=tab_selected)]),
            html.Div(id='tab-content'),
            dcc.Store(id="store-data", data=None if self.df is None else self._json_safe(self.df).to_dict("records"))
        ])

        @self.app.callback(Output('tab-content', 'children'), Input('tabs-main', 'value'))
        def render_tab_content(mod):
            if mod == 'contratos':
                sub_tabs = dcc.Tabs(id='sub-contratos', value='gerais', persistence=True, persistence_type='local',
                                    style={'backgroundColor': self.colors['white'],'marginTop':'6px'},
                                    children=[
                                        dcc.Tab(label='Gerais', value='gerais', style=sub_tab_base, selected_style=sub_tab_selected),
                                        dcc.Tab(label='Emergenciais', value='emergenciais', style=sub_tab_base, selected_style=sub_tab_selected),
                                    ])
                vision = dcc.Tabs(id='vision-contratos', value='diagnostico', persistence=True, persistence_type='local',
                                  style={'backgroundColor': self.colors['white'],'margin':'6px 0 10px'},
                                  children=[
                                      dcc.Tab(label='Execução (Diagnóstico)', value='diagnostico', style=sub_tab_base, selected_style=sub_tab_selected),
                                      dcc.Tab(label='Risco & Forecast', value='previsao', style=sub_tab_base, selected_style=sub_tab_selected),
                                  ])
                filtros = self.filtros_bar(self.df if self.df is not None else pd.DataFrame())
                whatif = html.Div([
                    html.Label("What-if (apenas em Forecast): aumentar propensão à prorrogação (p.p.)"),
                    dcc.Slider(id="s-prop-lift", min=0, max=40, step=5, value=0,
                               marks={i:f"+{i}" for i in range(0,41,10)},
                               persistence=True, persistence_type="session")
                ], style={'margin':'6px 0 12px'})

                return html.Div([html.Div([sub_tabs, vision]),
                                 html.Div([filtros, whatif], style={'background':self.colors['white']}),
                                 html.Div(id='content-contratos')])
            return no_update

        @self.app.callback(
            Output('content-contratos','children'),
            Input('sub-contratos','value'),
            Input('vision-contratos','value'),
            Input('f-ug','value'), Input('f-area','value'), Input('f-processo','value'),
            Input('s-prop-lift','value'),
            State('store-data','data'),
            prevent_initial_call=False
        )
        def render_contratos(sub, visao, ug, area, processo, prop_lift, data):
            # NORMALIZAÇÃO DEFENSIVA
            sub = sub or "gerais"
            visao = visao or "diagnostico"
            ug = ug or []
            area = area or []
            processo = processo or []
            prop_lift = prop_lift or 0

            if data is None:
                return html.Div([
                    html.H3("Aguardando dados", style={'color': self.colors['primary']}),
                    html.P(f'Coloque o CSV no caminho: "{self.csv_path}" e recarregue.',
                           style={'color': self.colors['secondary']})
                ])

            df = pd.DataFrame(data)
            if "fim" in df.columns and df["fim"].dtype != "datetime64[ns]":
                df["fim"] = pd.to_datetime(df["fim"], errors="coerce")
            if "inicio" in df.columns and df["inicio"].dtype != "datetime64[ns]":
                df["inicio"] = pd.to_datetime(df["inicio"], errors="coerce")

            if sub == "emergenciais":
                return html.Div([
                    html.Div([
                        html.H3("Emergenciais", style={'margin':'0 0 8px','color': self.colors['danger']}),
                        html.P("Monitoramento de emergenciais estava em implantação; retomar governança e painéis específicos. "
                               "O Subsecretário Sergio optou por finalizar o contrato e o projeto para análise dos contratos emergenciais e licitações.",
                               style={'margin':0,'color': self.colors['secondary']})
                    ], style={'padding':'22px','border':f'2px dashed {self.colors["danger"]}','borderRadius':'12px',
                              'background': '#fff5f5', 'maxWidth':'880px', 'margin':'24px auto', 'textAlign':'center'})
                ])

            df = self.apply_filters(df, ug, area, processo)

            try:
                if visao == "previsao":
                    return self._render_forecasting(df, prop_lift or 0)
                else:
                    return self._view_diagnostico(df)
            except Exception as e:
                logger.error(f"Erro no render: {e}")
                return html.Div([
                    html.H3("Erro no carregamento", style={'color': self.colors['danger']}),
                    html.Pre(f"Erro: {str(e)}", style={'color': self.colors['secondary'], 'whiteSpace':'pre-wrap'})
                ])

        return self.app

    def executar(self, port=8050):
        if not hasattr(self, "app") or self.app is None:
            self.criar_dashboard()
        port = int(os.environ.get("PORT", port))  # usa PORT do ambiente (Render/Heroku)
        host = "0.0.0.0"                           # escuta externamente no PaaS
        logger.info(f"Acesse: http://localhost:{port}")
        self.app.run(debug=False, port=port, host=host)

def main():
    dash = DashboardSEDUC()
    dash.criar_dashboard()
    dash.executar()

if __name__ == "__main__":
    main()
else:
    # Para execução em PaaS com Gunicorn: "dashboard:server"
    _dash = DashboardSEDUC()
    app = _dash.criar_dashboard()
    server = app.server
