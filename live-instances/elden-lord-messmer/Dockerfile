FROM python:3.12-slim
RUN useradd -m -u 10001 messmer
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py start.sh ./
RUN chmod +x start.sh && chown -R messmer:messmer /srv
USER messmer
EXPOSE 7000
CMD ["./start.sh"]
