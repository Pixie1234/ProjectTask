FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY energy_orchestrator ./energy_orchestrator

CMD ["python", "-m", "energy_orchestrator.main"]
