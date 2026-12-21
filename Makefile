.PHONY: demo-sample test

demo-sample:
	bash tooling/calyx-demo-sample.sh

test:
	python3 -m unittest discover -s tooling/tests -p "test_*.py"
