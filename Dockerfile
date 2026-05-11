FROM ubuntu:latest
LABEL authors="arturs"
WORKDIR /app
COPY . .
RUN apt-get update && apt-get install -y python3 && apt-get install -y python3-pip g++ librdkafka-dev
RUN g++ main.cpp -o gipoteza -lpthread
RUN pip install confluent-kafka quixstreams uuid --break-system-packages
CMD ["python3", "main.py"]

