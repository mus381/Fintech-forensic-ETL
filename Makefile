.PHONY: build up down run test clean

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

run:
	docker-compose exec etl python src/hello.py

test:
	docker-compose exec etl pytest tests/ -v

clean:
	docker-compose down -v
	rm -rf data/staging/* data/clean/* data/quarantine/*
