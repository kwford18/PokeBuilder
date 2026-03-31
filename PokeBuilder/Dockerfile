FROM python:3.9-slim
LABEL maintainer="Kailand Ford <kwf@uoregon.edu>"

RUN apt-get update -y
RUN apt-get install -y python3-dev build-essential

COPY . /pokebuilder
WORKDIR /pokebuilder

RUN pip install -r requirements.txt

ENTRYPOINT ["python"]
CMD ["pokebuilder_flask.py"]