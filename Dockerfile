FROM python:3.14-slim

WORKDIR /Dacite

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD [ "fastapi", "run" ]