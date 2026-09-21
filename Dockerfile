FROM python:3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv/fitlife
COPY requirements.txt ./
RUN pip install --no-cache-dir --require-hashes -r requirements.txt && useradd --create-home --uid 10001 fitlife
COPY --chown=fitlife:fitlife app ./app
COPY --chown=fitlife:fitlife alembic ./alembic
COPY --chown=fitlife:fitlife alembic.ini ./
RUN mkdir /data && chown fitlife:fitlife /data
USER fitlife
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health/ready', timeout=3)"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
