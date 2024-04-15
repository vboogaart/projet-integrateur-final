# syntax=docker/dockerfile:1.4
FROM python:3.10 AS builder

WORKDIR /src
COPY ./preprocess/requirements.txt /src
RUN apt update
RUN apt-get update && apt-get install -y swig && apt-get install -y libgl1-mesa-glx && apt-get install -y poppler-utils
RUN --mount=type=cache,target=/root/.cache/pip \
    pip3 install -r requirements.txt

COPY ./preprocess/*.py .
COPY ./*.py .

CMD ["python3", "preprocess.py"]
