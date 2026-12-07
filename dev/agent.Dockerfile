FROM python:3.13-slim
RUN pip install --no-cache-dir paho-mqtt
WORKDIR /app
COPY tools/fake_agent.py tools/fake_agent.py
COPY tests/fixtures tests/fixtures
ENTRYPOINT ["python3", "-u", "tools/fake_agent.py"]
