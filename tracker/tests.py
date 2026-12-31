from django.test import SimpleTestCase


class PageTests(SimpleTestCase):
    def test_every_page_opens(self):
        for name in ["", "explore/", "forecast/", "milestones/", "road/", "risks/", "about/"]:
            for dataset in ["notable", "all"]:
                response = self.client.get(f"/{name}?dataset={dataset}")
                self.assertEqual(response.status_code, 200, f"{name} {dataset}")

    def test_filter_and_export(self):
        response = self.client.get("/explore/export.csv?country=China&year_from=2020")
        self.assertEqual(response.status_code, 200)
        self.assertIn("model,date,company,country", response.content.decode()[:80])

    def test_custom_milestone(self):
        text = self.client.get("/milestones/?level=3e27").content.decode()
        self.assertIn("Your level", text)

    def test_bad_custom_milestone(self):
        text = self.client.get("/milestones/?level=abc").content.decode()
        self.assertIn("positive number", text)

    def test_backtest_and_quality(self):
        self.assertIn("Backtest", self.client.get("/forecast/").content.decode())
        self.assertIn("Data quality", self.client.get("/about/").content.decode())

    def test_four_svg_charts_and_three_countries(self):
        pages = ["/", "/forecast/", "/milestones/"]
        total = sum(self.client.get(p).content.decode().count("<svg") for p in pages)
        self.assertEqual(total, 4)
        self.assertNotIn("data:image", self.client.get("/").content.decode())
        self.assertNotIn("Canada", self.client.get("/explore/").content.decode())

    def test_agi_facts_page(self):
        text = self.client.get("/road/").content.decode()
        self.assertIn("Levels", text)
        self.assertIn("2047", text)

    def test_risks_page(self):
        text = self.client.get("/risks/").content.decode()
        for word in ["sandbox", "EIM1", "daughter", "Advantages"]:
            self.assertIn(word, text)
