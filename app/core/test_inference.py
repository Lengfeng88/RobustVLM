# test_inference.py
from app.core.inference import EdgeGuardInference

infer = EdgeGuardInference()
result = infer.predict("data/test/fog_3.png")
print(result)