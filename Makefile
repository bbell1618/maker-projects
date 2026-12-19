.PHONY: all test firmware
all: test
	python build.py

test:
	python -m unittest discover -s tests

firmware:
	pio run -d smart-candle/firmware
	pio run -d sensor-box/firmware
