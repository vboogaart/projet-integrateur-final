# syntax=docker/dockerfile:1.4
FROM python:3.10 AS builder

WORKDIR /src
COPY /gateway/requirements.txt /src

RUN --mount=type=cache,target=/root/.cache/pip \
    pip3 install -r requirements.txt

COPY ./authentication/*.py .
COPY ./gateway/*.py .

#TODO: Remove this line when reports container is created
COPY ./reports/*.py . 

RUN ls ..
COPY ./*.py .

RUN --mount=target=/var/lib/apt/lists,type=cache,sharing=locked \
    --mount=target=/var/cache/apt,type=cache,sharing=locked \
    # Need this because by default docker cleans all cached files after succesfull install.
    rm -f /etc/apt/apt.conf.d/docker-clean && \ 
    apt-get update && \
    apt-get -y --no-install-recommends install wkhtmltopdf

CMD ["python3", "gateway.py"]

FROM builder as dev-envs

RUN apk update && \
    apk add git &&

RUN <<EOF
addgroup -S docker
adduser -S --shell /bin/bash --ingroup docker vscode
EOF

# install Docker tools (cli, buildx, compose)
COPY --from=gloursdocker/docker / /

CMD ["python3", "gateway.py"]