import unittest
from reference import *
from jsonschema import ValidationError


class Test(unittest.TestCase):
    def setUp(self):
        self.p = json.loads(Path("contactpolicy.json").read_bytes())

    def runcheck(
        self,
        at="2027-01-02",
        c="supplier_portal",
        topic="automation",
        url="https://example.org/angebote",
        host="example.org",
    ):
        return evaluate(
            json.dumps(self.p).encode(), host, at + "T00:00:00Z", c, topic, url
        )

    def test_route(self):
        self.assertEqual(self.runcheck()["requests"], ["rfq-17"])

    def test_expiry(self):
        self.assertEqual(self.runcheck("2027-04-01")["status"], "outside_window")

    def test_deadline(self):
        self.assertEqual(self.runcheck("2027-02-01")["requests"], [])

    def test_topic(self):
        self.assertEqual(self.runcheck(topic="insurance")["status"], "declined")

    def test_interest(self):
        self.assertEqual(self.runcheck(topic="energy-efficiency")["status"], "no_match")

    def test_email(self):
        self.assertEqual(self.runcheck(c="email")["status"], "declined")

    def test_wrong(self):
        self.assertEqual(self.runcheck(url="https://example.org")["status"], "no_match")

    def test_pref(self):
        self.p["preferred"] = ["phone"]
        self.assertRaises(ValueError, self.runcheck)

    def test_host(self):
        self.assertRaises(ValueError, self.runcheck, host="fake.org")

    def test_extra(self):
        self.p["allowed"] = True
        self.assertRaises(ValidationError, self.runcheck)

    def test_duplicate(self):
        self.assertRaises(
            ValueError, json.loads, '{"a":1,"a":2}', object_pairs_hook=unique
        )

    def test_withdraw(self):
        self.p["requests"][0]["status"] = "withdrawn"
        self.assertEqual(self.runcheck()["requests"], [])

    def test_mailroute(self):
        self.p["channels"]["email"] = "accepted"
        self.p["routes"].append(
            dict(
                id="desk",
                channel="email",
                topics=["automation"],
                destination="buy@example.org",
            )
        )
        self.assertEqual(
            self.runcheck(c="email", url="buy@example.org")["status"], "route_match"
        )
        self.assertEqual(
            self.runcheck(c="email", url="info@example.org")["status"], "no_match"
        )

    def target(self, channel, destination):
        self.p["channels"].update(email="unspecified", supplier_portal="unspecified")
        self.p["channels"][channel] = "accepted"
        self.p.update(preferred=[], requests=[])
        self.p["routes"] = [
            dict(id="a", channel=channel, topics=["automation"], destination=destination)
        ]
        return self.runcheck(c=channel, url=destination)["status"]

    def test_subdomains(self):
        for ch, ok in [
            ("email", "buy@example.org"),
            ("email", "buy@www.example.org"),
            ("email", "buy@tokyo.office.example.org"),
            ("supplier_portal", "https://buy.example.org/offers"),
        ]:
            self.assertEqual(self.target(ch, ok), "route_match", ok)

    def test_foreign_hosts(self):
        for ch, bad in [
            ("email", "buy@example.com"),
            ("email", "buy@notexample.org"),
            ("email", "buy@example.org.evil.com"),
            ("email", "buy@-a.example.org"),
            ("supplier_portal", "https://notexample.org/offers"),
        ]:
            self.assertRaises(ValueError, self.target, ch, bad)
