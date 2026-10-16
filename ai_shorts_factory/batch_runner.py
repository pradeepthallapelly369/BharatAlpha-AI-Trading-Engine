"""
Batch Runner CLI
Generates batch viral short-form videos automatically (e.g. 5, 20, 50, 100 videos).
"""
import argparse
import random
import time
import json
from pathlib import Path
from datetime import datetime

from ai_shorts_factory.config import SUPPORTED_NICHES, DEFAULT_VOICE, OUTPUT_DIR
from ai_shorts_factory.engine.pipeline import ShortsPipeline
from ai_shorts_factory.challenge_tracker import record_videos_created

def run_batch(count=5, niche="random", voice=DEFAULT_VOICE, use_ai=False):
    pipeline = ShortsPipeline(voice=voice, use_ai=use_ai)
    date_str = datetime.now().strftime("%Y-%m-%d")
    batch_dir = OUTPUT_DIR / f"batch_{date_str}_{int(time.time())}"
    batch_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 65)
    print("🚀 AI SHORTS AUTOMATION BATCH GENERATOR")
    print(f"🎯 Target Count: {count} videos")
    print(f"📂 Output Directory: {batch_dir}")
    print(f"🎙️ Voice: {voice}")
    print(f"🏷️ Niche Strategy: {niche}")
    print("=" * 65)

    summary = []
    start_time = time.time()

    # Pre-calculate plan for structured niches like kids_pack or day2_pack
    if niche == "kids_pack":
        animals_count = count // 2
        dinos_count = count - animals_count
        plan = [("kids_animals", i) for i in range(animals_count)] + [("kids_dinos", j) for j in range(dinos_count)]
    elif niche in ("kids_space_ocean", "day2_pack"):
        space_count = count // 2
        ocean_count = count - space_count
        plan = [("kids_space", i) for i in range(space_count)] + [("kids_ocean", j) for j in range(ocean_count)]
    elif niche == "daily_15_pack":
        # 10 Daily Edutainment Facts + 5 Animated Kids Stories
        edutainment = [("kids_animals", 0), ("kids_dinos", 0), ("kids_space", 0), ("kids_ocean", 0),
                       ("kids_animals", 1), ("kids_dinos", 1), ("kids_space", 1), ("kids_ocean", 1),
                       ("kids_animals", 2), ("kids_dinos", 2)]
        stories = [("kids_stories", i % 5) for i in range(count - 10 if count > 10 else 5)]
        plan = (edutainment[:min(10, count)] + stories)[:count]
    elif niche == "kids_stories":
        plan = [("kids_stories", i % 5) for i in range(count)]
    else:
        plan = None

    for idx in range(1, count + 1):
        if plan and (idx - 1) < len(plan):
            item_niche, topic_idx = plan[idx - 1]
        elif niche == "random":
            valid_niches = [n for n in SUPPORTED_NICHES if n != "kids_pack"]
            item_niche = random.choice(valid_niches)
            topic_idx = None
        else:
            item_niche = niche
            topic_idx = None

        print()
        print(f"[Video {idx}/{count}] Generating for niche: '{item_niche}'...")
        v_start = time.time()
        
        item_dir = batch_dir / f"video_{idx:03d}_{item_niche}"
        try:
            meta = pipeline.generate(niche=item_niche, topic_index=topic_idx, output_folder=item_dir)
            meta["batch_index"] = idx
            summary.append(meta)
            elapsed = time.time() - v_start
            print(f"✅ Video {idx}/{count} completed in {elapsed:.1f}s: {meta['title']}")
        except Exception as e:
            print(f"❌ Error generating video {idx}: {e}")

    total_time = time.time() - start_time
    summary_path = batch_dir / "batch_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2))

    # Update challenge tracker
    if summary:
        record_videos_created(len(summary))

    print()
    print("=" * 65)
    print("🎉 BATCH GENERATION COMPLETED!")
    print(f"⏱️ Total Time: {total_time:.1f}s ({total_time / max(1, count):.1f}s per video)")
    print(f"📊 Total Videos Generated: {len(summary)}/{count}")
    print(f"📄 Summary Log: {summary_path}")
    print("=" * 65)
    return summary

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch generate short-form viral videos")
    parser.add_argument("--count", type=int, default=3, help="Number of videos to generate")
    parser.add_argument("--niche", type=str, default="random", choices=SUPPORTED_NICHES + ["random"], help="Niche to generate")
    parser.add_argument("--voice", type=str, default=DEFAULT_VOICE, help="Edge-TTS voice")
    parser.add_argument("--ai", action="store_true", help="Use local AI gateway for script generation")
    args = parser.parse_args()

    run_batch(count=args.count, niche=args.niche, voice=args.voice, use_ai=args.ai)
