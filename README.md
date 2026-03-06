# SongBench

Official repository for the paper:

**SongBench: A Fine-Grained Multi-Aspect Benchmark for Song Quality Assessment**

SongBench is a benchmark designed to evaluate the quality of AI-generated songs across multiple musical dimensions. 

⚠️ The full test dataset (lyrics and prompts) will be released after the review process.


## Quick Start

### Installation
```bash
git clone xxx
cd SongBench
pip install -r requirements.txt
```

evaluate:
```bash
python eval.py -i <input_audio_dir> -o <output_dir>
```

---

## Overview

SongBench contains song samples paired with structured lyrics and textual prompts. The benchmark is designed to assess generation quality from multiple aspects such as:

- Vocal
- Instrument
- Melody
- Structure
- Arrangement
- Mixing
- Musicality

---

## Data

SongBench provides two prompt datasets in JSON format.

### 1. OOD Test Prompts

The **out-of-distribution (OOD) test set** contains prompts used to generate songs for evaluation.  
Experimental results reported in the paper are primarily based on songs generated from these prompts.

### 2. Training Prompts

The **training prompt set** contains prompts used to generate audio samples during model training or evaluation data construction.

Each sample is represented as a JSON object containing:

- **idx**: sample identifier  
- **gt_lyric**: structured lyrics with section tags  
- **text_prompt**: textual description of musical style, emotion, and instrumentation  

Example:

```json
{
  "idx": "1",
  "gt_lyric": "[intro]\n\n[verse]\n漂泊在无尽的沧海\n寻觅那颗失落的心\n...",
  "text_prompt": "Pop Ballad (Mandopop), Resilient, Piano, Electric Guitar, String Section, Drum Kit"
}
```