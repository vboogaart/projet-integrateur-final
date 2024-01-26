# syntax=docker/dockerfile:1.4
FROM --platform=$BUILDPLATFORM python:3.10-alpine AS builder

WORKDIR /src
COPY ./preprocess/requirements.txt /src
RUN --mount=type=cache,target=/root/.cache/pip \
    pip3 install -r requirements.txt

COPY ./preprocess/*.py .
RUN ls ..
COPY ./schemas.py .

CMD ["python3", "preprocess.py"]

FROM builder as dev-envs

RUN <<EOF
apk update
apk add git
EOF

CMD ["python3", "preprocess.py"]
