import sys
sys.path.insert(0, '.')
from app.ai_engine.classification.classifier import classify

text = 'ge a : (gm | OR 34 HOURS gompeanon e Gris 4 ( | FOR SMS BOOKING eros TO 57333 a ITY BHARATGAS SERVICE 74), San | a out sto, 1) Sram'
print(classify(text))
