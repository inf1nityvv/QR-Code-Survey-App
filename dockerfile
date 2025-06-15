FROM ubuntu:24.04

RUN apt-get update && apt-get install -y \
    python3 python3-pip python3-venv python3-full curl

WORKDIR /app

COPY . /app

RUN python3 -m venv .venv && \ 
/app/.venv/bin/pip install --upgrade pip && \ 
/app/.venv/bin/pip install --no-cache-dir -r requirements.txt

EXPOSE 5000

CMD ["/app/.venv/bin/python", "app.py"]