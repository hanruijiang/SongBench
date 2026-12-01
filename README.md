# SongBench — Inference Only

This repository is an inference-only version of [Tencent/SongBench](https://github.com/Tencent/SongBench), a model for fine-grained song quality scoring. It returns seven scores on a 1–10 scale: Melody, Arrangement, Musicality, Vocal, Instrumental, Mixing and Structure.

## Installation

Python 3.11 is recommended. Install the dependencies:

```bash
git clone -b cleanup/inference-only --single-branch https://github.com/hanruijiang/SongBench.git
cd SongBench
pip install -r requirements.txt
```

The SongBench checkpoint is included at `ckpt/songbench.safetensors`. Audio inference loads `OpenMuQ/MuQ-large-msd-iter` from Hugging Face on first use; internet access or a cached copy is required. Inference using precomputed MuQ features does not load the MuQ model. CUDA is used automatically when available, otherwise CPU is used.

## Inference

```bash
# Single audio file
python inference.py -i song.mp3 -o results

# Text file containing one input path per line (relative to the working directory or absolute)
python inference.py -i audio_list.txt -o results

# All supported files in a directory (non-recursive)
python inference.py -i audio_directory -o results

# Force CPU
python inference.py -i song.wav -o results --use_cpu

# Precomputed MuQ layer-6 floating-point features, shape [T, 1024] or [1, T, 1024]
python inference.py -i features.npy -o results
```

Supported audio formats: WAV, MP3, FLAC. Audio is converted to mono at 24 kHz. Use `--checkpoint` to specify a different compatible checkpoint.

The output is a JSON file named `result_<input basename>.json` containing seven scores per input filename stem. Input filenames must have unique stems. Invalid inputs raise an error. No benchmark aggregate statistics are generated.

### Python API

```python
from inference import SongBench

model = SongBench()
scores = model.predict("song.wav")
print(scores)
```

## License and attribution

The original [SongBench license](LICENSE.txt) applies: academic use only, no commercial or production use. This project uses [MuQ](https://github.com/tencent-ailab/muq) and builds on [SongEval](https://github.com/ASLP-lab/SongEval).

Please cite the original [SongBench paper](https://arxiv.org/abs/2604.25937):

```bibtex
@misc{wu2026songbenchfinegrainedmultiaspectbenchmark,
  title={SongBench: A Fine-Grained Multi-Aspect Benchmark for Song Quality Assessment},
  author={Dapeng Wu and Shun Lei and Wei Tan and Guangzheng Li and Yunzhe Wang and Huaicheng Zhang and Lishi Zuo and Zhiyong Wu},
  year={2026},
  eprint={2604.25937},
  archivePrefix={arXiv},
  primaryClass={eess.AS},
  url={https://arxiv.org/abs/2604.25937}
}
```
