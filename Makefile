FLYWAY_IMG = flyway/flyway:10-alpine
DB_URL = jdbc:postgresql://host.docker.internal:5432/towdispatch
DB_USER = towadmin
DB_PASS = towpassword123

no-op:
	@echo "No-op target"
	@echo "This target does nothing"

infra-up:
	kubectl apply -f k8s/infra/postgres.yaml
	kubectl apply -f k8s/infra/elasticsearch.yaml

db-up:
	docker run --rm -v $(PWD)/migrations/postgres:/flyway/sql $(FLYWAY_IMG) \
		-url=$(DB_URL) -user=$(DB_USER) -password=$(DB_PASS) migrate

db-down:
	docker run --rm -v $(PWD)/migrations/postgres:/flyway/sql $(FLYWAY_IMG) \
		-url=$(DB_URL) -user=$(DB_USER) -password=$(DB_PASS) -cleanDisabled=false clean

elastic-init:
	python3 scripts/elastic_schema.py init

elastic-drop:
	python3 scripts/elastic_schema.py drop

seed:
	python3 scripts/seed_data.py

reset-all: db-down elastic-drop db-up elastic-init seed

test-hello:
	python3 tests/smoke/test_hello_tow.py

test-db:
	python3 tests/smoke/test_postgres.py

test-elastic:
	python3 tests/smoke/test_elasticsearch.py

test-search:
	python3 tests/smoke/test_search_api.py

smoke-test: test-hello test-db test-elastic test-search
