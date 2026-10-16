"""
Viral Script Generator for AI Shorts
Includes high-converting Kids / Children Edutainment & Viral niches.
"""
import random
import json
import requests
from ..config import SUPPORTED_NICHES

VIRAL_DATABASE = {
    "kids_animals": [
        {
            "image_topic": "Giant panda",
            "hook": "Did you know that baby pandas are smaller than a mouse when they are born?",
            "body": "It is true! When a tiny panda cub is born, it weighs only as much as an apple. It is pink, blind, and has no fur at all! But by eating thirty pounds of fresh crunchy bamboo every single day, they grow into giant, fluffy, ninety-kilo cuddle bears that love doing somersaults in the grass.",
            "cta": "Would you want to hug a giant fluffy panda? Tell me in the comments, and subscribe for more cute animal facts!"
        },
        {
            "image_topic": "Elephant",
            "hook": "Elephants have a secret superpower that humans cannot even hear!",
            "body": "Elephants can talk to their best friends from six miles away using super deep sound vibrations through the ground! They feel these secret rumbles through their giant soft feet. Even cooler? Baby elephants suck on their trunks for comfort, just like human babies suck their thumbs!",
            "cta": "Did you know baby elephants suck their trunks? Comment your favorite animal below and follow!"
        },
        {
            "image_topic": "Chameleon",
            "hook": "Chameleons have the coolest eyes in the entire animal kingdom!",
            "body": "A chameleon can look in two completely different directions at the exact same time! One eye can look up at a juicy flying bug while the other eye watches out for hungry birds behind him. And when they strike, their sticky tongue shoots out faster than a sports car!",
            "cta": "Could you imagine having 360 degree eyes? Hit that like button and subscribe for daily animal adventures!"
        },
        {
            "image_topic": "Cheetah",
            "hook": "Cheetahs are the fastest land animals on planet Earth, but did you know this?",
            "body": "A cheetah can sprint from zero to sixty miles per hour in just three seconds! That is faster than most supercars! But because running that fast makes them super tired, they can only sprint for about thirty seconds before they need a big cat nap under a shady tree.",
            "cta": "Who do you think would win: a cheetah or a race car? Drop your guess in the comments!"
        },
        {
            "image_topic": "Koala",
            "hook": "Koalas sleep for twenty-two hours every single day!",
            "body": "Imagine taking a twenty-two hour nap! Koalas eat eucalyptus leaves, which are super hard to digest, so their bodies need tons of sleepy energy to break them down. And fun fact: every single koala has unique fingerprints, just like human beings!",
            "cta": "Are you sleepy like a cute little koala? Double tap if you love cute animals!"
        },
        {
            "image_topic": "Penguin",
            "hook": "How do penguins propose to their girlfriends? You will not believe this!",
            "body": "Male gentoo penguins search the entire rocky beach to find the smoothest, most perfect pebble in the ocean. When he finds the prettiest rock, he waddles over and places it right at her feet. If she likes it, she puts it in her nest and they become best friends forever!",
            "cta": "Isn't that the cutest love story ever? Subscribe for more fun animal secrets!"
        }
    ],
    "kids_dinos": [
        {
            "image_topic": "Tyrannosaurus",
            "hook": "Did you know that the T-Rex had teeth the exact size of giant bananas?",
            "body": "The mighty Tyrannosaurus Rex had fifty to sixty razor-sharp teeth, and some were over twelve inches long! Their jaws were so powerful they could crush an entire car in a single bite. But despite being forty feet long, their tiny arms were shorter than an eight-year-old child arms!",
            "cta": "Could you beat a T-Rex in an arm wrestling match? Tell me below and subscribe for dino facts!"
        },
        {
            "image_topic": "Triceratops",
            "hook": "Triceratops had three giant horns on its face, but what were they for?",
            "body": "This legendary three-horned dinosaur had horns over three feet long! They used them like shields to protect their families from hungry carnivores. Even cooler? Their giant bony neck frill could change colors when they got excited or scared, like a giant mood ring!",
            "cta": "What is your favorite dinosaur of all time? Type it in the comments right now!"
        }
    ],
    "kids_space": [
        {
            "image_topic": "Jupiter",
            "hook": "Jupiter has a gigantic storm that is bigger than planet Earth!",
            "body": "Jupiter is the biggest planet in our solar system! Its famous Great Red Spot is a spinning hurricane that has been raging for over three hundred years. In fact, more than one thousand three hundred Earths could fit inside giant Jupiter like tiny marbles!",
            "cta": "Would you ever want to travel to space in a rocket? Let me know below!"
        },
        {
            "image_topic": "Saturn",
            "hook": "Did you know that Saturn would actually float in a giant bathtub?",
            "body": "Saturn has the most breathtaking glowing rings made of billions of sparkly chunks of ice and rock. But Saturn is mostly made of lightweight helium and hydrogen gas. If you found a swimming pool big enough, Saturn would bob up and down like a giant beach ball!",
            "cta": "Hit that subscribe button to explore the galaxy with us every day!"
        }
    ],
    "kids_riddles": [
        {
            "image_topic": "Clock",
            "hook": "Can you solve this tricky riddle in five seconds?",
            "body": "I have hands, but I can never clap. I have a face, but I can never smile. I keep running all day long, but I never move from my spot. What am I? Think fast! Five, four, three, two, one... The answer is a clock!",
            "cta": "Did you guess it right before the timer? Tell me your score in the comments!"
        }
    ],
    "did_you_know": [
        {
            "image_topic": "Honey",
            "hook": "Scientists just discovered something terrifying at the bottom of the Mariana Trench.",
            "body": "For decades, we believed nothing complex could survive at depths exceeding thirty-six thousand feet. But last month, an unmanned submersible recorded eerie, rhythmic tapping sounds echoing from the deepest chasm on Earth. When cameras turned, they captured a colossal, translucent silhouette shifting in the black water. It vanished before high-resolution scans could lock on.",
            "cta": "What do you think is hiding down there? Tell me in the comments, and follow for more insane ocean facts."
        }
    ],
    "reddit_stories": [
        {
            "image_topic": "Wedding",
            "hook": "AITA for refusing to give my wedding dress to my future sister-in-law after she ruined mine?",
            "body": "So I am getting married in two months. Last weekend, my fiance sister came over unannounced while I was at work. She went into my closet, forced herself into my custom wedding gown to take TikTok videos, and completely ripped the delicate French lace down the entire back seam. When I confronted her, she laughed and said I was overreacting.",
            "cta": "Am I being unreasonable or is this family completely insane? Let me know in the comments."
        }
    ],
    "dark_psychology": [
        {
            "image_topic": "Eye",
            "hook": "Three dark psychology tricks that allow you to read anyone in seconds.",
            "body": "Rule number one: The eye direction test. If someone is recounting an event and looks up to their left, they are accessing real memory. If they look up to their right, they are constructing an image and likely fabricating a lie. Rule number two: The silence trap. If someone gives you an incomplete answer, stay completely silent and maintain eye contact.",
            "cta": "Use these responsibly. Save this video so you do not forget them, and follow for master level human psychology."
        }
    ],
    "would_you_rather": [
        {
            "image_topic": "Money",
            "hook": "Would you rather have ten million dollars right now, OR have the ability to pause time for one hour every single day?",
            "body": "If you choose the ten million dollars, you can buy luxury homes, travel the globe, and never work another day in your life. But if you choose the pause time ability, you can master any skill, escape any dangerous situation, and walk into any room unseen.",
            "cta": "Which one are you picking? Comment ten million or time pause, and lets see what the majority votes."
        }
    ],
    "scary_mysteries": [
        {
            "image_topic": "Airplane",
            "hook": "The mysterious voicemail left on a missing pilot phone that NASA classified.",
            "body": "In 1978, pilot Frederick Valentich was flying over Bass Strait when he radioed air traffic control reporting a strange craft hovering above his plane. His final words were: It is orbiting above me. It is not an aircraft. Then, seventeen seconds of metallic screeching followed before complete radio silence.",
            "cta": "Alien abduction or secret military test? Drop your vote below and subscribe for terrifying mysteries."
        }
    ],
    "stoic_discipline": [
        {
            "image_topic": "Marcus Aurelius",
            "hook": "Marcus Aurelius wrote this single rule two thousand years ago to cure anxiety forever.",
            "body": "You have power over your mind, not outside events. Realize this, and you will find unstoppable strength. Ninety-nine percent of what causes you stress today will not matter in five years, and certainly will not matter in ten.",
            "cta": "Drop a 100 in the comments if you are focusing on self-mastery today. Follow for daily stoic wisdom."
        }
    ]
}

class ScriptGenerator:
    def __init__(self, use_ai=False, api_url="http://127.0.0.1:20128/v1/chat/completions"):
        self.use_ai = use_ai
        self.api_url = api_url

    def generate_script(self, niche="kids_animals", custom_topic=None):
        if niche not in SUPPORTED_NICHES:
            niche = "kids_animals"

        pool = VIRAL_DATABASE.get(niche, VIRAL_DATABASE["kids_animals"])
        chosen = random.choice(pool)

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
            "niche": niche,
            "image_topic": chosen.get("image_topic", "Animal")
        }
