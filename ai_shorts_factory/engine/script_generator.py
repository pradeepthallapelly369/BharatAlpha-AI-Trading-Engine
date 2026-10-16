"""
Viral Script Generator for AI Shorts
Supports both AI-generated scripts (via OmniRoute / OpenAI / Gemini) 
and high-converting procedural viral templates for 100% offline generation.
"""
import random
import json
import os
import requests

from ..config import SUPPORTED_NICHES

# High-converting viral templates across top niches
VIRAL_DATABASE = {
    "did_you_know": [
        {
            "hook": "Scientists just discovered something terrifying at the bottom of the Mariana Trench.",
            "body": "For decades, we believed nothing complex could survive at depths exceeding thirty-six thousand feet. But last month, an unmanned submersible recorded eerie, rhythmic tapping sounds echoing from the deepest chasm on Earth. When cameras turned, they captured a colossal, translucent silhouette shifting in the black water. It vanished before high-resolution scans could lock on. Even more bizarre? The ocean temperature around the probe spiked by fifteen degrees.",
            "cta": "What do you think is hiding down there? Tell me in the comments, and follow for more insane ocean facts."
        },
        {
            "hook": "Here is a psychological fact that will completely change how you look at people.",
            "body": "When someone laughs in a group of people, they will instinctively look at the person they feel closest to or the one they secretly want to impress. If you want to know who has a secret crush or who respects who the most in any room, tell a joke and immediately watch everyone eyes. It never fails.",
            "cta": "Try this tomorrow with your friend group and come back to tell me what you saw. Hit that subscribe button."
        },
        {
            "hook": "Your brain is lying to you every single second, and here is proof.",
            "body": "Did you know that you are technically living eighty milliseconds in the past? Your brain takes time to process visual light, audio frequencies, and physical touch. To stop you from feeling lagging, your brain stitches together a fabricated real-time simulation of reality. You have never experienced the present moment in your entire life.",
            "cta": "Did that just blow your mind? Double tap and follow for daily reality glitches."
        },
        {
            "hook": "This ancient Egyptian discovery was so disturbing that researchers refused to publish it.",
            "body": "In 1994, an excavation team uncovered an unmarked tomb in Saqqara. Inside, they found no golden jewelry or royal hieroglyphs. Instead, they discovered thirty identical sarcophagi arranged in a circle, facing inwards. When opened, every single mummy had its hands tied behind its back and their mouths wide open in an eternal scream. No historical records explain who they were or why they were condemned.",
            "cta": "Why do you think they were erased from history? Drop your best theory below."
        },
        {
            "hook": "If you ever see square waves in the ocean, get out of the water immediately.",
            "body": "This phenomenon is known as a cross sea. It happens when two opposing weather systems collide, creating underwater currents with devastating power. Even the world most experienced Olympic swimmers cannot escape a cross sea. The rip tides beneath the surface pull you down in seconds, and rescue boats often capsize trying to reach victims.",
            "cta": "Share this with someone who loves the beach to save a life, and follow for more survival facts."
        }
    ],
    "dark_psychology": [
        {
            "hook": "Three dark psychology tricks that allow you to read anyone in seconds.",
            "body": "Rule number one: The eye direction test. If someone is recounting an event and looks up to their left, they are accessing real memory. If they look up to their right, they are constructing an image and likely fabricating a lie. Rule number two: The silence trap. If someone gives you an incomplete answer, stay completely silent and maintain eye contact. The awkward pressure forces them to keep talking and reveal the truth. Rule number three: Notice how they treat people who cannot do anything for them.",
            "cta": "Use these responsibly. Save this video so you do not forget them, and follow for master level human psychology."
        },
        {
            "hook": "If someone tries to manipulate or disrespect you in public, use this exact psychological comeback.",
            "body": "Do not get angry, do not raise your voice, and never insult them back. That gives them emotional leverage. Instead, look directly into their eyes with a completely calm, bored expression. Pause for two full seconds, then ask softly: Are you okay? This flips the spotlight onto their insecurity and makes them look completely unhinged in front of everyone.",
            "cta": "Try this once and watch how fast people back down. Follow for daily mental warfare tactics."
        },
        {
            "hook": "How to make anyone immediately addicted to talking to you.",
            "body": "Humans are hardwired to love people who make them feel understood. When someone tells you a story, do not jump in with your own experience. Instead, summarize the emotion behind what they just said using their own keywords. When they feel truly seen, their brain releases dopamine, associating you with comfort and trust.",
            "cta": "Would you use this technique? Let me know below and subscribe for more communication secrets."
        }
    ],
    "reddit_stories": [
        {
            "hook": "AITA for refusing to give my wedding dress to my future sister-in-law after she ruined mine?",
            "body": "So I am getting married in two months. Last weekend, my fiance sister came over unannounced while I was at work. She went into my closet, forced herself into my custom wedding gown to take TikTok videos, and completely ripped the delicate French lace down the entire back seam. When I confronted her, she laughed and said I was overreacting. My mother-in-law now expects me to pay for the repairs AND let her wear my secondary designer reception dress.",
            "cta": "Am I being unreasonable or is this family completely insane? Let me know in the comments."
        },
        {
            "hook": "I secretly checked my husband phone and discovered why our savings account was empty.",
            "body": "For six months, our shared mortgage savings had been slowly disappearing. Every time I asked, he claimed business was slow and inflation was hitting his agency. Yesterday, his phone buzzed on the kitchen counter while he was in the shower. It was a notification from a luxury jeweler congratulating him on purchasing a fifteen thousand dollar diamond tennis bracelet. The problem? My birthday was four months ago, and our anniversary is next winter.",
            "cta": "What would you do if you were in my shoes? Follow for Part Two."
        }
    ],
    "would_you_rather": [
        {
            "hook": "Would you rather have ten million dollars right now, OR have the ability to pause time for one hour every single day?",
            "body": "If you choose the ten million dollars, you can buy luxury homes, travel the globe, and never work another day in your life. But if you choose the pause time ability, you can master any skill, escape any dangerous situation, walk into any high-stakes exam or casino, and nobody on Earth will ever know your secret.",
            "cta": "Which one are you picking? Comment ten million or time pause, and lets see what the majority votes."
        },
        {
            "hook": "Only geniuses get all three questions right. Would you rather have photographic memory OR the ability to read minds?",
            "body": "Photographic memory means you instantly remember every book, face, and line of code you ever glance at. Reading minds means you always know what people truly think about you, but you can never turn the voices off. Next question: Would you rather know when you die or how you die? And finally: Never eat your favorite food again or only listen to one song forever?",
            "cta": "Put your answers in the comments and subscribe to test your IQ tomorrow."
        }
    ],
    "scary_mysteries": [
        {
            "hook": "The mysterious voicemail left on a missing pilot phone that NASA classified.",
            "body": "In 1978, pilot Frederick Valentich was flying over Bass Strait when he radioed air traffic control reporting a strange craft hovering above his plane. His final words were: It is orbiting above me. It is not an aircraft. Then, seventeen seconds of metallic screeching followed before complete radio silence. Neither the plane nor the pilot was ever found, but forty years later, a leaked audio file emerged.",
            "cta": "Alien abduction or secret military test? Drop your vote below and subscribe for terrifying mysteries."
        }
    ],
    "stoic_discipline": [
        {
            "hook": "Marcus Aurelius wrote this single rule two thousand years ago to cure anxiety forever.",
            "body": "You have power over your mind, not outside events. Realize this, and you will find unstoppable strength. Ninety-nine percent of what causes you stress today will not matter in five years, and certainly will not matter in ten. When you stop trying to control how people act, how the economy shifts, or what happened yesterday, you regain total mastery over yourself.",
            "cta": "Drop a 100 in the comments if you are focusing on self-mastery today. Follow for daily stoic wisdom."
        }
    ]
}

class ScriptGenerator:
    def __init__(self, use_ai=False, api_url="http://127.0.0.1:20128/v1/chat/completions"):
        self.use_ai = use_ai
        self.api_url = api_url

    def generate_script(self, niche="did_you_know", custom_topic=None):
        """
        Generates a 30-45 second viral script with hook, body, and CTA.
        Returns dict with: title, hook, body, cta, full_text, word_count, niche
        """
        if niche not in SUPPORTED_NICHES:
            niche = random.choice(SUPPORTED_NICHES)

        # If user enabled AI and local server is reachable, try AI generation
        if self.use_ai:
            ai_script = self._generate_with_ai(niche, custom_topic)
            if ai_script:
                return ai_script

        # Fallback to high-converting procedural viral bank
        pool = VIRAL_DATABASE.get(niche, VIRAL_DATABASE["did_you_know"])
        chosen = random.choice(pool)

        # Assemble full spoken text
        full_text = f"{chosen["hook"]} {chosen["body"]} {chosen["cta"]}"
        words = full_text.split()

        title = chosen["hook"][:60] + "..."

        return {
            "title": title,
            "hook": chosen["hook"],
            "body": chosen["body"],
            "cta": chosen["cta"],
            "full_text": full_text,
            "word_count": len(words),
            "niche": niche
        }

    def _generate_with_ai(self, niche, custom_topic=None):
        prompt = f"""Write an addictive, viral short-form video script (YouTube Shorts / TikTok / Reels) in the {niche} niche.
{f"Topic: {custom_topic}" if custom_topic else ""}
Requirements:
1. Duration: Exactly 35-45 seconds when spoken (~90-120 words).
2. Format:
- Hook (first 3 seconds, must evoke extreme curiosity or shock)
- Fast-paced Body (rhythm, punchy sentences, zero filler)
- CTA (ask viewers to comment their opinion/choice and subscribe)
Return strict JSON with keys: title, hook, body, cta, full_text."""

        try:
            res = requests.post(
                self.api_url,
                json={
                    "model": "gpt-4o",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.8
                },
                timeout=10
            )
            if res.status_code == 200:
                data = res.json()
                raw_content = data["choices"][0]["message"]["content"]
                # Clean JSON markdown fences
                if "```json" in raw_content:
                    raw_content = raw_content.split("```json")[1].split("```")[0].strip()
                elif "```" in raw_content:
                    raw_content = raw_content.split("```")[1].split("```")[0].strip()
                parsed = json.loads(raw_content)
                parsed["word_count"] = len(parsed["full_text"].split())
                parsed["niche"] = niche
                return parsed
        except Exception:
            pass
        return None
