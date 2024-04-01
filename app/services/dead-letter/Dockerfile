# syntax=docker/dockerfile:1.4
FROM --platform=$BUILDPLATFORM python:3.10 AS builder

WORKDIR /src
COPY ./dead-letter/requirements.txt /src
RUN --mount=type=cache,target=/root/.cache/pip \
    pip3 install -r requirements.txt

COPY ./dead-letter/*.py .
RUN ls ..
COPY ./*.py .

CMD ["python3", "dead-letter.py"]

FROM builder as dev-envs

RUN <<EOF
apk update
apk add git
EOF

CMD ["python3", "dead-letter.py"]
