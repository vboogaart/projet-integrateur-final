# syntax=docker/dockerfile:1.4
FROM --platform=$BUILDPLATFORM python:3.10-alpine AS builder

RUN tree ./
RUN tree ./
RUN tree ./
RUN tree ./
RUN tree ./
RUN ls -l ./
RUN ls -a
RUN pip install --no-cache-dir flask
RUN pip install --no-cache-dir pymongo
RUN pip install --no-cache-dir debugpy

COPY . .

# Install additional dependencies for development (if needed)
RUN apk update && \
    apk add git
