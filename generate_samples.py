"""generate_samples.py - Creates the sample outputs required by the task (3 topics).
Needs your key:   set OPENROUTER_API_KEY=your_key   (Windows CMD)
Run:              python generate_samples.py
Results are saved in the sample_outputs folder.
"""
import os

from generator import GenerationError, count_stats, generate, get_api_key

SAMPLES = [
    ("Blog post", "The benefits of learning Python in 2026", "Friendly"),
    ("Social media caption", "Launching a new eco-friendly water bottle", "Funny"),
    ("Text summary", "How machine learning helps recommend movies on streaming platforms", "Informative"),
]

key = get_api_key()
os.makedirs("sample_outputs", exist_ok=True)
for i, (ctype, topic, tone) in enumerate(SAMPLES, 1):
    try:
        text = generate(ctype, topic, tone, key)
    except GenerationError as e:
        print(f"Sample {i} failed: {e}")
        continue
    stats = count_stats(text)
    path = f"sample_outputs/sample_{i}_{ctype.split()[0].lower()}.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"Type: {ctype}\nTopic: {topic}\nTone: {tone}\n"
                f"Words: {stats['words']}  Characters: {stats['chars']}\n\n{text}\n")
    print("Saved", path)
