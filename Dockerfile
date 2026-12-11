FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt . 
RUN pip install --no-cache-dir -r requirements.txt
COPY app /app/app
COPY static /app/static
EXPOSE 8000
RUN useradd --create-home appuser \
    && mkdir -p /app/data \
    && chown appuser /app/data
USER appuser
CMD ["uvicorn","app.main:app","--host", "0.0.0.0","--port","8000"]
