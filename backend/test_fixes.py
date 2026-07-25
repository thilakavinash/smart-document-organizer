from app.ai_engine.classification.classifier import classify

t1 = "atul kumar singh saersyx / dob : 20/04/1999 363 / male"
print("KumarSingh:", classify(t1))

t2 = "account number: amount: mode of transfer: transaction date: narration by salary transaction details xxxxxxkx4246 26/767.00 other 06/02/2026"
print("Feb2026.png:", classify(t2))
