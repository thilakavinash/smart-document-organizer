import re


class KeyValueExtractor:

    def extract(self, text):

        pairs = {}

        pattern = re.findall(

            r"([A-Za-z0-9 /]+)\s*[:]\s*(.+)",

            text,

        )

        for k, v in pattern:

            pairs[k.strip()] = v.strip()

        return pairs