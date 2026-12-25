import unittest
from unittest.mock import patch

import build


class RulesTest(unittest.TestCase):
    def test_skip(self):
        result = build.merge_skip("skip-proxy = {{skip}}",
                                  "skip-proxy = localhost, *.local\n[Rule]",
                                  ["*.LOCAL", "*.yizhongyun.com"])
        self.assertEqual(result, "skip-proxy = localhost, *.local, *.yizhongyun.com")

    def test_personal(self):
        start = "[Skip]\n[Rule]\nDOMAIN,alpha.example,DIRECT\n"
        self.assertEqual(build.parse_personal(start+"DOMAIN, ALPHA.EXAMPLE, direct")[1],
                         ["DOMAIN,alpha.example,DIRECT"])
        for line in ["FINAL,PROXY", "DOMAIN,alpha.example,REJECT", "IP-CIDR,invalid,DIRECT"]:
            with self.assertRaises(ValueError):
                build.parse_personal(start + line)

    def test_order(self):
        source = ("skip-proxy = localhost\n[Rule]\n" +
                  "DOMAIN-SUFFIX,example.org,PROXY\n"*15000 +
                  "DOMAIN-SUFFIX,ads.example.org,REJECT\n"*30000 +
                  build.NEWS+"\nFINAL,DIRECT\n[URL Rewrite]\n")
        original = build.read
        def read(name):
            if name == "personal.ini":
                return "[Skip]\n[Rule]\nDOMAIN,login.example.org,DIRECT"
            return original(name)
        with patch.object(build, "read", read):
            conf = build.generate(source)
            self.assertLess(conf.index("login.example.org"), conf.index("DOMAIN-SUFFIX,example.org"))
            self.assertIn(source.split("[Rule]")[1].split("[URL Rewrite]")[0], conf)
            self.assertEqual(conf.count("FINAL,DIRECT"), 1)
            for broken in [source[:500], source.replace("FINAL,DIRECT", "FINAL,PROXY")]:
                with self.assertRaises(ValueError):
                    build.generate(broken)

if __name__ == "__main__":
    unittest.main()
