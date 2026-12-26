FROM python:3.15-slim
WORKDIR /srv
RUN python -m pip install --no-cache-dir --upgrade "setuptools>=83.0.0"
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
RUN useradd --uid 10001 appuser
USER 10001
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
