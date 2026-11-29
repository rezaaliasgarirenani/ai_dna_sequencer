# MinION streaming research

- [`report/`](report/) holds the [technical note](report/MinION_Streaming_Research_Note.pdf) and [waveform PNG](report/minion_waveform.png).
- [`data/`](data/) holds the generated filter results.
- [`code/`](code/) holds the waveform analysis and compute estimate scripts.
- [`third_party/`](third_party/) holds the recorded MinION input, archived settings, Dorado model, and pinned MinKNOW API. Treat these as reference inputs.

Run from the repo root with Python 3.11+. The waveform script uses NumPy and Matplotlib.

```sh
python3 code/analyze_capture.py
python3 code/estimate_compute.py
```

To fetch the pinned API after cloning, run `git submodule update --init`.
