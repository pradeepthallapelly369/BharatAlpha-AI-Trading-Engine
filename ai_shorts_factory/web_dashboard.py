"""
AI Shorts Web Dashboard
Interactive web interface for generating, previewing, and scheduling viral short videos.
"""
import os
import json
import uvicorn
from pathlib import Path
from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from ai_shorts_factory.config import OUTPUT_DIR, SUPPORTED_NICHES, DEFAULT_VOICE
from ai_shorts_factory.engine.pipeline import ShortsPipeline
from ai_shorts_factory.challenge_tracker import load_state, log_progress

app = FastAPI(title="AI Shorts Studio")

# Mount output folder to stream videos
app.mount("/static/output", StaticFiles(directory=str(OUTPUT_DIR)), name="output")

class GenerateRequest(BaseModel):
    niche: str = "did_you_know"
    voice: str = DEFAULT_VOICE
    custom_topic: str = None

class BatchRequest(BaseModel):
    niche: str = "kids_pack"
    count: int = 5
    voice: str = DEFAULT_VOICE

class LogRequest(BaseModel):
    day: int
    videos: int
    views: int
    subs: int = 0
    income: float = 0.0

@app.get("/api/videos")
def get_videos():
    results = []
    for meta_file in sorted(OUTPUT_DIR.glob("**/metadata.json"), key=os.path.getmtime, reverse=True):
        try:
            data = json.loads(meta_file.read_text())
            # Convert absolute path to relative web url
            video_rel = Path(data["video_path"]).relative_to(OUTPUT_DIR)
            data["web_video_url"] = f"/static/output/{video_rel}"
            if data.get("thumbnail_path"):
                thumb_rel = Path(data["thumbnail_path"]).relative_to(OUTPUT_DIR)
                data["web_thumb_url"] = f"/static/output/{thumb_rel}"
            results.append(data)
        except Exception:
            continue
    return results

@app.post("/api/generate")
def generate_short(req: GenerateRequest, background_tasks: BackgroundTasks):
    pipeline = ShortsPipeline(voice=req.voice)
    meta = pipeline.generate(niche=req.niche, custom_topic=req.custom_topic)
    return {"status": "success", "video": meta}

@app.post("/api/generate-batch")
def generate_batch_endpoint(req: BatchRequest, background_tasks: BackgroundTasks):
    from ai_shorts_factory.batch_runner import run_batch
    background_tasks.add_task(run_batch, count=req.count, niche=req.niche, voice=req.voice)
    return {"status": "batch_started", "niche": req.niche, "count": req.count}

@app.get("/api/youtube/schedule-plan")
def get_youtube_schedule():
    from ai_shorts_factory.engine.youtube_uploader import YouTubeUploader
    batches = sorted([b for b in OUTPUT_DIR.glob("batch_*") if b.is_dir()], key=os.path.getmtime, reverse=True)
    if not batches:
        return {"status": "no_batches", "plan": []}
    uploader = YouTubeUploader()
    plan = uploader.schedule_batch(batches[0], start_hour=11, interval_hours=3, dry_run=True)
    return {"status": "success", "batch": batches[0].name, "plan": plan}

@app.get("/api/challenge")
def get_challenge():
    return load_state()

@app.post("/api/challenge/log")
def log_challenge(req: LogRequest):
    log_progress(req.day, req.videos, req.views, req.subs, req.income)
    return {"status": "success", "state": load_state()}

@app.get("/", response_class=HTMLResponse)
def index():
    niches_opts = "".join([f"<option value='{n}'>{n.replace('_', ' ').title()}</option>" for n in SUPPORTED_NICHES])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Shorts Studio - 60-Day Challenge</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg: #090a10;
            --card: #121420;
            --accent: #6366f1;
            --accent-glow: rgba(99, 102, 241, 0.25);
            --text: #f8fafc;
            --text-muted: #94a3b8;
            --border: #1e2238;
            --success: #10b981;
        }}
        * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Plus Jakarta Sans', sans-serif; }}
        body {{ background: var(--bg); color: var(--text); padding: 24px; min-height: 100vh; }}
        .header {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 24px; border-bottom: 1px solid var(--border); margin-bottom: 24px; }}
        .logo {{ font-size: 24px; font-weight: 800; background: linear-gradient(135deg, #a855f7, #6366f1); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
        .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 28px; }}
        .stat-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px; }}
        .stat-val {{ font-size: 28px; font-weight: 800; color: var(--text); margin-top: 6px; }}
        .stat-lbl {{ font-size: 13px; color: var(--text-muted); font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }}
        .actions-panel {{ background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 22px; margin-bottom: 32px; display: flex; gap: 14px; align-items: center; flex-wrap: wrap; }}
        select, input, button {{ padding: 12px 18px; border-radius: 10px; border: 1px solid var(--border); background: #1a1d30; color: white; font-size: 15px; outline: none; }}
        button.btn-primary {{ background: linear-gradient(135deg, #6366f1, #4f46e5); border: none; font-weight: 700; cursor: pointer; transition: 0.2s; }}
        button.btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 8px 20px var(--accent-glow); }}
        .videos-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 24px; }}
        .video-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 16px; overflow: hidden; display: flex; flex-direction: column; }}
        .video-preview {{ width: 100%; aspect-ratio: 9/16; background: #000; object-fit: cover; border-bottom: 1px solid var(--border); }}
        .video-info {{ padding: 16px; flex-grow: 1; display: flex; flex-direction: column; justify-content: space-between; }}
        .video-title {{ font-size: 14px; font-weight: 700; line-height: 1.4; margin-bottom: 10px; }}
        .copy-btn {{ background: #232742; border: 1px solid var(--border); font-size: 12px; font-weight: 600; cursor: pointer; padding: 8px 12px; border-radius: 8px; margin-top: 8px; width: 100%; }}
        .copy-btn:hover {{ background: #2f3458; }}
        .badge {{ display: inline-block; padding: 4px 10px; font-size: 11px; font-weight: 700; border-radius: 6px; background: rgba(99, 102, 241, 0.15); color: #818cf8; margin-bottom: 8px; }}
    </style>
</head>
<body>
    <div class="header">
        <div>
            <div class="logo">⚡ AI SHORTS FACTORY</div>
            <p style="color: var(--text-muted); font-size: 14px; margin-top: 4px;">60-Day Challenge • 100 Videos/Day Automation Matrix</p>
        </div>
        <div style="font-weight: 700; color: var(--success); font-size: 14px; background: rgba(16, 185, 129, 0.1); padding: 8px 16px; border-radius: 20px; border: 1px solid rgba(16, 185, 129, 0.3);">
            ● System Operational
        </div>
    </div>

    <div class="stats-grid" id="stats">
        <div class="stat-card"><div class="stat-lbl">Day of Challenge</div><div class="stat-val" id="day-val">1 / 60</div></div>
        <div class="stat-card"><div class="stat-lbl">Videos Generated</div><div class="stat-val" id="vids-val">0</div></div>
        <div class="stat-card"><div class="stat-lbl">Total Views</div><div class="stat-val" id="views-val">0</div></div>
        <div class="stat-card"><div class="stat-lbl">Estimated Revenue</div><div class="stat-val" id="income-val">$0.00</div></div>
    </div>

    <div class="actions-panel">
        <span style="font-weight: 700; font-size: 15px;">🎬 Quick Create:</span>
        <select id="niche-select">
            {niches_opts}
        </select>
        <button class="btn-primary" id="btn-gen" onclick="generateShort()">⚡ Generate 1 Short</button>
        <button class="btn-primary" style="background: linear-gradient(135deg, #10b981, #059669);" onclick="generateBatch(5)">🚀 Batch (5)</button>
        <button class="btn-primary" style="background: linear-gradient(135deg, #f59e0b, #d97706);" onclick="generateKidsPack(10)">👶 10 Kids Pack</button>
        <button class="btn-primary" style="background: linear-gradient(135deg, #8b5cf6, #6d28d9);" onclick="generateDaily15Pack()">✨ 15 Daily Pack (10 Facts + 5 Stories)</button>
        <button class="btn-primary" style="background: linear-gradient(135deg, #ec4899, #be185d);" onclick="viewYouTubeSchedule()">📅 YouTube Schedule</button>
        <span id="loading-msg" style="color: #a855f7; font-weight: 600; display: none;">⏳ Generating... please wait (~25s)</span>
    </div>

    <!-- YouTube Schedule Modal -->
    <div id="schedule-modal" style="display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.85); z-index: 100; padding: 32px; overflow-y: auto;">
        <div style="max-width: 800px; margin: 0 auto; background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 24px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                <h3 style="font-size: 20px; font-weight: 800;">📅 YouTube Automated Posting Matrix</h3>
                <button onclick="document.getElementById('schedule-modal').style.display='none'" style="cursor: pointer; padding: 6px 14px; background: #374151; border: none; border-radius: 8px;">✕ Close</button>
            </div>
            <div id="schedule-content" style="font-size: 14px; line-height: 1.6; color: var(--text-muted);">
                Loading schedule matrix...
            </div>
        </div>
    </div>

    <h2 style="font-size: 20px; margin-bottom: 18px; font-weight: 800;">🔥 Video Library (Ready to Upload)</h2>
    <div class="videos-grid" id="videos-grid">
        <!-- Rendered dynamically -->
    </div>

    <script>
        let videosCache = [];

        async function loadData() {{
            // Challenge metrics
            const cRes = await fetch('/api/challenge');
            const cData = await cRes.json();
            document.getElementById('day-val').innerText = cData.current_day + ' / ' + cData.target_days;
            document.getElementById('views-val').innerText = (cData.metrics.total_views || 0).toLocaleString();
            document.getElementById('income-val').innerText = '$' + (cData.metrics.estimated_income_usd || 0).toFixed(2);

            // Videos
            const vRes = await fetch('/api/videos');
            videosCache = await vRes.json();
            document.getElementById('vids-val').innerText = videosCache.length;

            const grid = document.getElementById('videos-grid');
            grid.innerHTML = '';
            videosCache.forEach((v, idx) => {{
                const card = document.createElement('div');
                card.className = 'video-card';
                card.innerHTML = `
                    <video class="video-preview" src="${{v.web_video_url}}" controls preload="metadata"></video>
                    <div class="video-info">
                        <div>
                            <span class="badge">${{v.niche}} • ${{v.duration_seconds}}s</span>
                            <div class="video-title">${{v.title}}</div>
                        </div>
                        <div style="display: flex; flex-direction: column; gap: 4px;">
                            <button class="copy-btn" onclick="navigator.clipboard.writeText('${{v.title.replace(/'/g, "\\'")}}')">📋 Copy Title</button>
                            <button class="copy-btn" onclick="navigator.clipboard.writeText('${{v.hashtags_str}}')">🏷️ Copy Hashtags</button>
                            <button class="copy-btn" onclick="navigator.clipboard.writeText('${{v.pin_comment.replace(/'/g, "\\'")}}')">💬 Copy Pin Comment</button>
                            <button class="copy-btn" style="background: #312e81; color: #c7d2fe;" onclick="copyFullKit(${{idx}})">📦 Copy Full YouTube Kit</button>
                        </div>
                    </div>
                `;
                grid.appendChild(card);
            }});
        }}

        function copyFullKit(idx) {{
            const v = videosCache[idx];
            const kit = `=== TITLE ===\n${{v.title}}\n\n=== DESCRIPTION ===\n${{v.description}}\n\n=== TAGS ===\n${{v.hashtags.join(', ')}}\n\n=== PIN COMMENT ===\n${{v.pin_comment}}`;
            navigator.clipboard.writeText(kit);
            alert('✅ Copied complete YouTube / TikTok upload kit to clipboard!');
        }}

        async function generateShort() {{
            const niche = document.getElementById('niche-select').value;
            const loader = document.getElementById('loading-msg');
            const btn = document.getElementById('btn-gen');
            loader.style.display = 'inline';
            btn.disabled = true;

            try {{
                await fetch('/api/generate', {{
                    method: 'POST',
                    headers: {{'Content-Type': 'application/json'}},
                    body: JSON.stringify({{niche}})
                }});
                await loadData();
            }} catch(e) {{
                alert('Error generating video: ' + e);
            }} finally {{
                loader.style.display = 'none';
                btn.disabled = false;
            }}
        }}

        async function generateBatch(count) {{
            const niche = document.getElementById('niche-select').value;
            alert(`🚀 Starting batch of ${{count}} videos (${{niche}}) in the background!\nRefresh in 2-3 minutes to view rendered videos.`);
            await fetch('/api/generate-batch', {{
                method: 'POST',
                headers: {{'Content-Type': 'application/json'}},
                body: JSON.stringify({{niche, count}})
            }});
        }}

        async function generateKidsPack(count) {{
            alert(`👶 Starting batch of ${{count}} Kids Edutainment videos (5 Animals + 5 Dinosaurs) in the background!\nRefresh in 3-4 minutes to view rendered videos.`);
            await fetch('/api/generate-batch', {{
                method: 'POST',
                headers: {{'Content-Type': 'application/json'}},
                body: JSON.stringify({{niche: 'kids_pack', count}})
            }});
        }}

        async function generateDaily15Pack() {{
            alert(`✨ Starting 15-video daily batch (10 Edutainment Facts + 5 Animated Moral Stories) in the background!\nRefresh in 4-5 minutes to view rendered videos.`);
            await fetch('/api/generate-batch', {{
                method: 'POST',
                headers: {{'Content-Type': 'application/json'}},
                body: JSON.stringify({{niche: 'daily_15_pack', count: 15}})
            }});
        }}

        async function viewYouTubeSchedule() {{
            const modal = document.getElementById('schedule-modal');
            const content = document.getElementById('schedule-content');
            modal.style.display = 'block';
            content.innerHTML = 'Fetching automated schedule...';

            try {{
                const res = await fetch('/api/youtube/schedule-plan');
                const data = await res.json();
                if(data.status === 'no_batches') {{
                    content.innerHTML = '<p>No batches found yet. Generate a batch first!</p>';
                    return;
                }}
                let html = `<p style="margin-bottom: 12px; color: #fff;"><strong>Latest Batch:</strong> <code>${{data.batch}}</code> (${{data.plan.length}} videos)</p>`;
                html += '<div style="display: flex; flex-direction: column; gap: 10px;">';
                data.plan.forEach(p => {{
                    html += `
                        <div style="background: #1a1d30; padding: 12px 16px; border-radius: 8px; border: 1px solid var(--border);">
                            <div style="color: #818cf8; font-weight: 700; font-size: 13px;">#${{p.index}} • Scheduled: ${{p.scheduled_for}} UTC</div>
                            <div style="color: #fff; font-weight: 600; margin-top: 4px;">${{p.result.title}}</div>
                        </div>
                    `;
                }});
                html += '</div>';
                content.innerHTML = html;
            }} catch(e) {{
                content.innerHTML = '<p style="color: #ef4444;">Error loading schedule: ' + e + '</p>';
            }}
        }}

        loadData();
    </script>
</body>
</html>"""

if __name__ == "__main__":
    uvicorn.run("ai_shorts_factory.web_dashboard:app", host="0.0.0.0", port=8099, reload=False)
