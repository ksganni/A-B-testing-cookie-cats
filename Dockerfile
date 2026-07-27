FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY scripts ./scripts
COPY tests ./tests
COPY data ./data
COPY pytest.ini .

ENV PYTHONPATH=/app/src
ENV MPLBACKEND=Agg

CMD ["python", "scripts/run_analysis.py"]
