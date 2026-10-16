"""
Metadata Engine
Generates viral titles, SEO descriptions, hashtags, and engagement pin comments for YouTube Shorts, TikTok, and Reels.
"""

NICHE_TAGS = {
    "kids_animals": ["#shorts", "#animalsforkids", "#cuteanimals", "#wildlifefacts", "#funfacts", "#learnontiktok", "#edutainment", "#kidsoftiktok"],
    "kids_dinos": ["#shorts", "#dinosaurs", "#dinosaurfacts", "#jurassic", "#kidslearning", "#trex", "#funfacts", "#edutainment"],
    "kids_space": ["#shorts", "#spacefacts", "#kidslearning", "#astronomyforkids", "#solarsystem", "#planets", "#funfacts", "#edutainment"],
    "kids_riddles": ["#shorts", "#riddlesforkids", "#brainteasers", "#quiztime", "#smartkids", "#kidsriddles", "#puzzle", "#trivia"],
    "did_you_know": ["#shorts", "#facts", "#didyouknow", "#mindblowing", "#interestingfacts", "#curiosity", "#learnontiktok", "#viral"],
    "reddit_stories": ["#shorts", "#reddit", "#redditstories", "#storytime", "#askreddit", "#aita", "#confession", "#viralvideo"],
    "dark_psychology": ["#shorts", "#psychology", "#darkpsychology", "#manipulation", "#bodylanguage", "#mindset", "#humanbehavior", "#tips"],
    "would_you_rather": ["#shorts", "#wouldyourather", "#quiz", "#trivia", "#questionoftheday", "#challenge", "#interactive", "#fyp"],
    "scary_mysteries": ["#shorts", "#mystery", "#creepy", "#scary", "#conspiracy", "#unsolved", "#terrifying", "#history"],
    "stoic_discipline": ["#shorts", "#stoicism", "#discipline", "#motivation", "#mindset", "#marcusaurelius", "#success", "#growth"]
}

class MetadataEngine:
    def __init__(self):
        pass

    def generate_metadata(self, script_info):
        niche = script_info.get("niche", "did_you_know")
        hook = script_info.get("hook", "")
        body = script_info.get("body", "")
        cta = script_info.get("cta", "")

        tags = NICHE_TAGS.get(niche, NICHE_TAGS["did_you_know"])
        hashtags_str = " ".join(tags[:5])

        if niche.startswith("kids"):
            emojis = ["🦁", "🦕", "✨", "🌟", "🐾", "🎈", "🦖"]
            sub_cta = "🔔 Subscribe for daily fun & educational adventures! 🎈"
        else:
            emojis = ["🤯", "😱", "⚠️", "🔥", "👀", "🤫"]
            sub_cta = "🔔 Subscribe for daily mind-blowing shorts!"

        clean_hook = hook.rstrip(".!?")
        title = f"{clean_hook} {emojis[hash(hook) % len(emojis)]} #shorts"
        if len(title) > 95:
            title = title[:90] + "... #shorts"

        desc_lines = [
            hook,
            "",
            body,
            "",
            sub_cta,
            "",
            " ".join(tags)
        ]
        description = "\n".join(desc_lines)

        pin_comment = f"💬 {cta} (Pinning the smartest reply! 👇)"

        return {
            "title": title,
            "description": description,
            "hashtags": tags,
            "hashtags_str": hashtags_str,
            "pin_comment": pin_comment,
            "niche": niche
        }
