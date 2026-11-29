"""Compute raw payload and dense MAC rate for the bundled Dorado model."""

from pathlib import Path
import tomllib

third_party = Path(__file__).resolve().parents[1] / "third_party"
config = tomllib.loads((third_party / "dorado_fast_v5.2.0.toml").read_text())
channels = 512
rate = config["run_info"]["sample_rate"]
chunk = config["basecaller"]["chunksize"]
overlap = config["basecaller"]["overlap"]

stride, macs = 1, 0
for layer in config["encoder"]["sublayers"]:
    kind = layer["type"]
    if kind == "convolution":
        stride *= layer["stride"]
        macs += layer["insize"] * layer["size"] * layer["winlen"] / stride
    elif kind == "lstm":
        size = layer["size"]
        macs += 4 * size * (layer["insize"] + size) / stride
    elif kind == "linearcrfencoder":
        scores = layer["n_base"] ** (layer["state_len"] + 1)
        macs += layer["insize"] * scores / stride

for sampling_rate in (4000, rate):
    print(f"{sampling_rate} Hz: {channels * sampling_rate * 16 / 1e6:.3f} Mbit/s")
throughput = channels * rate * macs / 1e9
print(f"{macs:,.0f} MAC/sample")
print(f"{throughput:.2f} GMAC/s before overlap, {throughput * chunk / (chunk - overlap):.2f} with overlap")
print(f"50 mW target: {0.05 / (channels * rate) * 1e9:.2f} nJ/input sample")
