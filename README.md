# SongBench

Official repository for the paper:

**SongBench: A Fine-Grained Multi-Aspect Benchmark for Song Quality Assessment**

SongBench is a benchmark designed to evaluate the quality of AI-generated songs across multiple musical dimensions. 

⚠️ The full test dataset (lyrics and prompts) will be released after the review process.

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

Each sample in test dataset is represented as a JSON object containing:

- **idx**: sample identifier  
- **gt_lyric**: structured lyrics with section tags  
- **text_prompt**: textual description of musical style and attributes  

Example:

```json
{
  "idx": "1",
  "gt_lyric": "[intro]\n\n[verse]\n漂泊在无尽的沧海\n寻觅那颗失落的心\n...",
  "text_prompt": "Pop Ballad (Mandopop), Resilient, Piano, Electric Guitar, String Section, Drum Kit"
}
```