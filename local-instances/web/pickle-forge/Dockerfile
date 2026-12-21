FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
RUN printf '%s\n' 'shellmates{local_test_pickle_forge_flag}' > /flag.txt
EXPOSE 8000
CMD ["python3", "app.py"]
