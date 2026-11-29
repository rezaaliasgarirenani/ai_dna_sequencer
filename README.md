# MinION streaming research

- [`report/`](report/) holds the [technical note](report/MinION_Streaming_Research_Note.pdf) and [waveform PNG](report/minion_waveform.png).
- [`data/`](data/) holds the generated filter results.
- [`code/analysis.ipynb`](code/analysis.ipynb) holds the waveform analysis and compute estimate.
- [`other/`](other/) holds the recorded MinION input, archived settings, Dorado model, and pinned MinKNOW API. Treat these as reference inputs.

Open the notebook and run both cells with a Python 3.11+ kernel that has NumPy and Matplotlib.

To fetch the pinned API after cloning, run `git submodule update --init`.
