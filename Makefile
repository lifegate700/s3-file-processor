.PHONY: install test lint synth deploy destroy

install:
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt

test:
	pytest tests/ -v --cov=stacks --cov-report=term-missing

lint:
	ruff check stacks/ lambda/ tests/

synth:
	cdk synth

deploy:
	cdk deploy --require-approval never

destroy:
	cdk destroy
