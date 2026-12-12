FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY freightline freightline
EXPOSE 8762
CMD ["uvicorn", "freightline.app:app", "--host", "0.0.0.0", "--port", "8762"]
