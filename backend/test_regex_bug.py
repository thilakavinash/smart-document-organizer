import re

kw = "dob :"
text = "atul kumar singh saersyx / dob : 20/04/1999 363 / male"

pattern = r"\b" + re.escape(kw) + r"\b"
print("Pattern:", pattern)
print("Match with \\b:", bool(re.search(pattern, text)))

pattern_no_b = re.escape(kw)
print("Match without \\b:", bool(re.search(pattern_no_b, text)))
