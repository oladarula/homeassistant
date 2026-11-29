FROM python:3.12-alpine@sha256:c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89
RUN pip install --no-cache-dir paho-mqtt==2.1.0
COPY helios.py bridge.py /app/
WORKDIR /app
USER nobody
CMD ["python", "-u", "bridge.py"]
