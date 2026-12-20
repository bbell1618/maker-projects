import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image


class PortfolioTests(unittest.TestCase):
    def test_links(self):
        for doc in [Path("README.md"), *Path(".").glob("*/*.md")]:
            links = re.findall(r'\]\(([^)]+)\)|src="([^"]+)"', doc.read_text())
            for href, src in links:
                path = (href or src).split("#")[0]
                if path and "://" not in path:
                    self.assertTrue((doc.parent / path).exists(), f"{doc} links to {path}")

    def test_gallery(self):
        for cad in Path(".").glob("*/cad"):
            self.assertIn(str(cad.parent) + "/", Path("README.md").read_text())
            guide = (cad.parent / "README.md").read_text()
            self.assertIn("Brandon Bell", guide)
            self.assertIn("cad/iso.png", guide)
            for png in cad.glob("*.png"):
                self.assertIn(png.name, guide)
                with Image.open(png) as im:
                    im.verify()

    def test_diagrams(self):
        for project in ("smart-candle", "sensor-box"):
            ElementTree.parse(Path(project) / "wiring.svg")
