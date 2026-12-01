"""Run SongBench inference on audio or precomputed MuQ features."""

import argparse
import json
import warnings
from pathlib import Path

import numpy as np
import torch
from safetensors.torch import load_file

from model import Generator


DEFAULT_CHECKPOINT = Path(__file__).resolve().parent / "ckpt/songbench.safetensors"
SCORE_NAMES = (
    "Melody", "Arrangement", "Musicality", "Vocal",
    "Instrumental", "Mixing", "Structure",
)
AUDIO_EXTENSIONS = {".wav", ".mp3", ".flac"}
INPUT_EXTENSIONS = AUDIO_EXTENSIONS | {".npy"}


class SongBench:
    def __init__(self, checkpoint=DEFAULT_CHECKPOINT, use_cpu=False):
        self.device = torch.device(
            "cuda" if torch.cuda.is_available() and not use_cpu else "cpu"
        )
        self.model = Generator(
            in_features=1024, ffd_hidden_size=4096,
            num_classes=7, attn_layer_num=4,
        )
        state = load_file(str(checkpoint), device="cpu")
        # Never score with randomly initialized parameters missing from a checkpoint.
        keys = self.model.load_state_dict(state, strict=False)
        if keys.missing_keys:
            raise RuntimeError(f"Checkpoint missing required keys: {keys.missing_keys}")
        if keys.unexpected_keys:
            warnings.warn(
                f"Checkpoint contains unused keys: {keys.unexpected_keys}",
                RuntimeWarning, stacklevel=2,
            )
        self.model = self.model.to(self.device).eval()
        self.muq = None

    @torch.no_grad()
    def predict(self, input_path):
        """Return the seven scores for one audio file or MuQ feature array."""
        path = Path(input_path)
        suffix = path.suffix.lower()

        if suffix == ".npy":
            features = np.load(path, allow_pickle=False)
            if not np.issubdtype(features.dtype, np.floating):
                raise ValueError(f"Expected floating-point MuQ features: {path}")
            if features.ndim == 2:
                features = features[None, ...]
            features = torch.as_tensor(features, dtype=torch.float32, device=self.device)
        elif suffix in AUDIO_EXTENSIONS:
            import librosa
            from muq import MuQ

            if self.muq is None:
                self.muq = MuQ.from_pretrained("OpenMuQ/MuQ-large-msd-iter")
                self.muq = self.muq.to(self.device).eval()
            wav, _ = librosa.load(str(path), sr=24000, mono=True)
            audio = torch.as_tensor(wav, device=self.device).unsqueeze(0)
            features = self.muq(audio, output_hidden_states=True)["hidden_states"][6]
        else:
            raise ValueError(f"Unsupported input: {path}")

        if (
            features.ndim != 3 or features.shape[0] != 1
            or features.shape[1] == 0 or features.shape[2] != 1024
        ):
            raise ValueError(f"Invalid MuQ features: {path}; expected [T, 1024] or [1, T, 1024]")
        if not torch.isfinite(features).all():
            raise ValueError(f"Non-finite MuQ features: {path}")

        scores = self.model(features).squeeze(0)
        if not torch.isfinite(scores).all():
            raise ValueError(f"Non-finite scores: {path}")

        return {name: round(score.item(), 4) for name, score in zip(SCORE_NAMES, scores)}


def collect_inputs(input_path):
    path = Path(input_path)
    if path.is_dir():
        files = sorted(
            p for p in path.iterdir()
            if p.is_file() and p.suffix.lower() in INPUT_EXTENSIONS
        )
    elif path.is_file():
        if path.suffix.lower() in INPUT_EXTENSIONS:
            files = [path]
        else:
            files = [
                Path(line.strip()) for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
    else:
        raise FileNotFoundError(path)
    if not files:
        raise ValueError(f"No supported input files found: {path}")
    for file in files:
        if not file.is_file():
            raise FileNotFoundError(file)
        if file.suffix.lower() not in INPUT_EXTENSIONS:
            raise ValueError(f"Unsupported input: {file}")
    if len({file.stem for file in files}) != len(files):
        raise ValueError("Input filenames must have unique stems to avoid overwriting scores.")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input_path", required=True, type=Path,
                        help="Audio/NPY file, text file of paths, or directory")
    parser.add_argument("-o", "--output_dir", required=True, type=Path)
    parser.add_argument("--checkpoint", type=Path, default=DEFAULT_CHECKPOINT)
    parser.add_argument("--use_cpu", "--use-cpu", action="store_true")
    args = parser.parse_args()

    files = collect_inputs(args.input_path)
    scorer = SongBench(checkpoint=args.checkpoint, use_cpu=args.use_cpu)
    results = {}
    for file in files:
        print(f"Scoring {file}", flush=True)
        results[file.stem] = scorer.predict(file)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    output_path = args.output_dir / f"result_{args.input_path.resolve().name}.json"
    output_path.write_text(
        json.dumps(results, indent=4, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(f"Results saved to {output_path}")


if __name__ == "__main__":
    main()
