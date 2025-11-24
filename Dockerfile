FROM postgres:15

ENV POSTGRES_DB=juegosdb
ENV POSTGRES_USER=admin
ENV POSTGRES_PASSWORD=pisaconpina

COPY init.sql /docker-entrypoint-initdb.d/