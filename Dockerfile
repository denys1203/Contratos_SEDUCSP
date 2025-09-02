FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Dependências básicas (build e fontes para Plotly)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential fonts-dejavu-core && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie todo o projeto (inclua o CSV para ficar imutável no build)
COPY . .

# Porta padrão do Cloud Run
ENV PORT=8080
CMD ["gunicorn","dashboard:server","--bind","0.0.0.0:8080","--workers","2","--threads","8","--timeout","120"]
