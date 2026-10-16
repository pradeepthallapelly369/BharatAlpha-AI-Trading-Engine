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

    for idx in range(1, count + 1):
        item_niche = random.choice(SUPPORTED_NICHES) if niche == "random" else niche
        print()
        print(f"[Video {idx}/{count}] Generating for niche: '{item_niche}'...")
        v_start = time.time()
        
        item_dir = batch_dir / f"video_{idx:03d}_{item_niche}"
        try:
            meta = pipeline.generate(niche=item_niche, output_folder=item_dir)
            meta["batch_index"] = idx
            summary.append(meta)
            elapsed = time.time() - v_start
            print(f"✅ Video {idx}/{count} completed in {elapsed:.1f}s: {meta["title"]}")
        except Exception as e:
            print(f"❌ Error generating video {idx}: {e}")

    total_time = time.time() - start_time
    summary_path = batch_dir / "batch_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2))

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
