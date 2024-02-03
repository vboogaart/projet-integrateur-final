# syntax=docker/dockerfile:1.4
FROM --platform=$BUILDPLATFORM python:3.10-alpine AS builder

WORKDIR /src
COPY ./database_read_api/requirements.txt /src
RUN --mount=type=cache,target=/root/.cache/pip \
    pip3 install -r requirements.txt

COPY ./database_read_api/*.py .
RUN ls ..
COPY ./*.py .

COPY . .

CMD ["python3", "read_api.py"]

FROM builder as dev-envs

RUN <<EOF
apk update
apk add git
EOF

CMD ["python3", "read_api.py"]