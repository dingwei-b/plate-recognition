# DDOT PARSeq-Tiny Inference

[Download the inference ZIP](DDOT-PARSeq-Tiny-75.5.zip). It contains the checkpoint, `infer.py`, the PARSeq runtime, and the Python requirements.

The model was fine-tuned for 10 epochs using labels from Qwen with five examples. It correctly read 151 of 200 human-checked DDOT plates (75.5% exact plate-number accuracy).

Use Python 3.10 or 3.11. Unzip the package and run these commands from the extracted folder:

```bash
python -m pip install -r requirements.txt
python infer.py path/to/plate.jpg
```

Pass a cropped plate image or a folder of crops. The script runs on CPU by default and prints one JSON result per image. The README inside the ZIP also shows how to load the model from Python.
