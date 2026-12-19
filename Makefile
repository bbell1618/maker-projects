PROJECTS := smart-candle sensor-box keycaps cookie-cutters book-dice-box
.PHONY: all test firmware $(PROJECTS)
all: $(PROJECTS)
	python -m unittest discover -s tests

$(PROJECTS):
	python build.py $@

test:
	python -m unittest discover -s tests

firmware:
	pio run -d smart-candle/firmware
	pio run -d sensor-box/firmware
