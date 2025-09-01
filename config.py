#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Configurações centralizadas para o Sistema SEDUC
"""

import os
from pathlib import Path

# ---------- Configurações de Arquivos ----------
PROJECT_ROOT = Path(__file__).parent
DEFAULT_CSV_PATH = "Dados CED 12.08.csv"
OUT_PDF = "relatorio_contratos.pdf"
ASSETS_DIR = "assets"
TEMP_FIGS_DIR = "temp_figures"

# ---------- Configurações de Cores ----------
COLORS = {
    "primary": "#1f2937",      # Texto principal
    "accent": "#2563eb",       # Azul de destaque
    "light": "#f3f4f6",        # Fundo claro
    "gray": "#6b7280",         # Texto secundário
    "success": "#059669",       # Verde de sucesso
    "warning": "#d97706",       # Amarelo de aviso
    "danger": "#dc2626",        # Vermelho de erro
}

# ---------- Configurações de Dashboard ----------
DASHBOARD_CONFIG = {
    "port": 8050,
    "debug": False,
    "host": "0.0.0.0",
    "graph_height": 360,
    "table_height": 280,
    "gantt_height": 380,
}

# ---------- Configurações de Relatório ----------
REPORT_CONFIG = {
    "page_size": "A4",
    "margins": {
        "top": 2.8,      # cm
        "bottom": 1.6,   # cm
        "left": 1.5,     # cm
        "right": 1.5,    # cm
    },
    "font_sizes": {
        "h1": 18,
        "h2": 14,
        "body": 11.5,
        "small": 9,
    },
}

# ---------- Configurações de Gráficos ----------
GRAPH_CONFIG = {
    "default_width": 1280,
    "default_height": 720,
    "scale": 2,
    "template": "plotly_white",
    "font_size": 16,
    "title_font_size": 22,
}

# ---------- Configurações de Logging ----------
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "logs/seduc.log",
}

# ---------- Configurações de Deploy ----------
DEPLOY_CONFIG = {
    "gunicorn_workers": 4,
    "gunicorn_bind": "0.0.0.0:8000",
    "gunicorn_timeout": 120,
}

# ---------- Validações ----------
def validate_config():
    """Valida se todas as configurações necessárias estão presentes"""
    required_files = [
        DEFAULT_CSV_PATH,
        ASSETS_DIR,
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"Arquivos obrigatórios não encontrados: {missing_files}")
        print("Verifique se o arquivo 'Base CED' está presente na raiz do projeto")
        return False
    
    return True

def create_directories():
    """Cria diretórios necessários se não existirem"""
    directories = [
        TEMP_FIGS_DIR,
        "logs",
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

# ---------- Configurações de Ambiente ----------
def get_env_config():
    """Retorna configurações baseadas em variáveis de ambiente"""
    return {
        "debug": os.getenv("FLASK_ENV") == "development",
        "port": int(os.getenv("PORT", DASHBOARD_CONFIG["port"])),
        "csv_path": os.getenv("CSV_PATH", DEFAULT_CSV_PATH),
    }

# ---------- Inicialização ----------
if __name__ == "__main__":
    print("Configurações do Sistema SEDUC:")
    print(f"CSV Path: {DEFAULT_CSV_PATH}")
    print(f"Assets Dir: {ASSETS_DIR}")
    print(f"Dashboard Port: {DASHBOARD_CONFIG['port']}")
    
    if validate_config():
        print("✓ Configuração válida")
        create_directories()
        print("✓ Diretórios criados")
    else:
        print("✗ Configuração inválida")
