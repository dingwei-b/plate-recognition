# DDOT PARSeq-Tiny Inference

The model was fine-tuned for 10 epochs using labels from Qwen with five examples. It correctly read 151 of 200 human-checked DDOT plates (75.5% exact plate-number accuracy).

Use Python 3.10 or 3.11. Clone the repository and run the model on the included public sample crop:

```bash
git clone https://github.com/dingwei-b/plate-recognition.git
cd plate-recognition
python -m pip install -r ddot_inference/requirements.txt
python ddot_inference/infer.py data/ocr/crops/test/us_test_001_1.png
```

Pass your own cropped plate image or a folder of crops in place of the sample path. The script loads the [DDOT weights](parseq-tiny-ddot-75.5.pt) from this folder and uses the PARSeq code under `vendor/parseq`. It runs on CPU by default and prints one JSON result per image. The `plate` field contains the normalized plate number.

To use the model from Python, run this code from the repository root:

```python
from PIL import Image
from ddot_inference.infer import Recognizer

reader = Recognizer()
with Image.open("data/ocr/crops/test/us_test_001_1.png") as image:
    print(reader.predict([image])[0]["plate"])
```
