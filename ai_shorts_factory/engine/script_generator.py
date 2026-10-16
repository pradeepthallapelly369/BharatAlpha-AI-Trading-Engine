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
        },
        {
            "image_topic": "Sea otter",
            "hook": "Did you know that sea otters hold hands while they sleep so they do not float away?",
            "body": "Sea otters are the cutest creatures in the ocean! When they take a nap, they wrap themselves in giant kelp seaweed and hold hands with their best friends so the ocean waves will not drift them apart. Even cooler? Every otter has a special pouch under their arm where they keep their favorite rock for cracking open clams!",
            "cta": "Isn't holding hands while sleeping the cutest thing ever? Comment below and subscribe for cute animal facts!"
        },
        {
            "image_topic": "Giraffe",
            "hook": "A giraffe tongue is twenty-one inches long and completely blue-purple!",
            "body": "Giraffes are the tallest animals in the entire world! Their tongues are almost two feet long, and they are dark blue-purple so they do not get a sunburn while snacking on tall acacia trees all afternoon! Plus, giraffes sleep for only thirty minutes a day, often standing straight up!",
            "cta": "Could you imagine having a two-foot long blue tongue? Drop an emoji and subscribe for more animal fun!"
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
        },
        {
            "image_topic": "Velociraptor",
            "hook": "Did you know that real velociraptors were actually covered in fluffy feathers?",
            "body": "In the movies, velociraptors look like giant scaly lizards, but real paleontologists proved they actually had fluffy feathers and bird wings! They were also about the size of a friendly turkey! But don't let their small size fool you, they had lightning quick reflexes and a giant curved sickle claw on each foot.",
            "cta": "Would you want a pet feather velociraptor? Tell me in the comments, and subscribe for more dino facts!"
        },
        {
            "image_topic": "Brachiosaurus",
            "hook": "Brachiosaurus was taller than a four-story building!",
            "body": "Brachiosaurus was one of the biggest gentle giants to ever walk the earth! Their necks were over thirty feet long, allowing them to munch on delicious tree branches that no other dinosaur could reach. And their heart was as big as a refrigerator just to pump blood all the way up to their head!",
            "cta": "Could you imagine seeing a dinosaur taller than your house? Tell me below and follow for daily dino facts!"
        },
        {
            "image_topic": "Stegosaurus",
            "hook": "Stegosaurus had a giant armored body, but a brain the size of a tiny walnut!",
            "body": "Even though Stegosaurus weighed over five tons and was thirty feet long, its brain was no bigger than a little walnut or ping pong ball! But they had seventeen giant diamond-shaped plates on their back and four lethal three-foot spikes on their tail to smash attacking predators!",
            "cta": "Would you rather have giant armor plates or a spiky tail? Let me know below and subscribe!"
        },
        {
            "image_topic": "Ankylosaurus",
            "hook": "Ankylosaurus was a real-life walking armored battle tank!",
            "body": "Ankylosaurus was covered from head to tail in thick bony armor plates, and even had armored eyelids! At the end of its tail was a massive fifty-pound solid bone club that could swing with enough force to shatter the legs of a T-Rex in one strike!",
            "cta": "Who would win in a fight: a T-Rex or an Ankylosaurus? Drop your vote in the comments!"
        },
        {
            "image_topic": "Spinosaurus",
            "hook": "Spinosaurus was even bigger and longer than the mighty T-Rex!",
            "body": "Spinosaurus is the largest carnivorous dinosaur ever discovered! It had a gigantic six-foot tall sail on its back, a snout shaped like a crocodile, and webbed feet for swimming. It spent most of its time hunting giant eight-foot fish in ancient rivers!",
            "cta": "Did you know there was a dinosaur bigger than T-Rex? Hit that like button and subscribe!"
        }
    ],
    "kids_space": [
        {
            "image_topic": "Jupiter",
            "scene_topics": ["Jupiter planet", "Great Red Spot", "Jupiter atmosphere storms"],
            "hook": "Jupiter has a gigantic monster storm that is bigger than planet Earth!",
            "body": "Jupiter is the colossal king of our solar system! Its famous Great Red Spot is a spinning cosmic hurricane that has been raging for over three hundred years. In fact, more than one thousand three hundred planet Earths could fit inside giant Jupiter like tiny little marbles!",
            "cta": "Would you ever want to travel through space in a supersonic rocket? Tell me below and subscribe!"
        },
        {
            "image_topic": "Saturn",
            "scene_topics": ["Saturn rings", "Saturn planet space", "Cassini Saturn rings"],
            "hook": "Did you know that giant planet Saturn would actually float in a bathtub?",
            "body": "Saturn has the most breathtaking glowing rings made of billions of sparkly chunks of ice, dust, and cosmic rocks. But Saturn is mostly made of lightweight helium and hydrogen gas. If you found an ocean or swimming pool big enough, giant Saturn would bob up and down like a giant beach ball!",
            "cta": "Isn't a floating planet insane? Hit that subscribe button to explore the universe every day!"
        },
        {
            "image_topic": "Moon",
            "scene_topics": ["Moon surface", "Apollo astronaut footprint moon", "Earth from moon"],
            "hook": "Footprints on the moon will stay there for over a million years!",
            "body": "When astronauts walked on the moon in nineteen sixty-nine, they left footprints in the powdery lunar dust. Because the moon has no atmosphere, there is no wind to blow the dust away and no rain to wash them clean! Those footprints will look brand new for millions of years!",
            "cta": "Would you want to walk on the moon and leave your own footprint? Let me know in the comments!"
        },
        {
            "image_topic": "Mars",
            "scene_topics": ["Mars planet", "Olympus Mons Mars", "Mars rover surface"],
            "hook": "Mars has a volcano three times taller than Mount Everest!",
            "body": "Olympus Mons on planet Mars is the biggest volcano in the entire solar system! It is so tall that its peak actually pokes out into the vacuum of space, and it is so wide that the entire country of France could fit inside its base! Plus, sunset on the red planet Mars glows an eerie alien blue!",
            "cta": "Would you rather climb a volcano on Mars or swim on Europa? Comment your vote below and follow!"
        },
        {
            "image_topic": "Black hole",
            "scene_topics": ["Supermassive black hole", "Black hole visualization", "Messier 87 black hole"],
            "hook": "If you fell into a black hole, time would literally freeze for you!",
            "body": "A black hole is the most mysterious monster in the cosmos! Its gravity is so incredibly powerful that not even light can escape its grasp. As you get closer, gravity stretches you out like a long strand of spaghetti in a process scientists actually call spaghettification! And to someone watching from far away, you would appear frozen in time forever!",
            "cta": "Are you fascinated or terrified by black holes? Drop a comment and subscribe for space secrets!"
        }
    ],
    "kids_ocean": [
        {
            "image_topic": "Blue whale",
            "scene_topics": ["Blue whale ocean", "Balaenoptera musculus", "Whale breaching"],
            "hook": "A blue whale heart is the exact same size as a bumper car!",
            "body": "The blue whale is the biggest animal that has ever lived on planet Earth, even bigger than the largest dinosaur! Its heart weighs four hundred pounds, and its tongue weighs as much as an entire adult elephant! When a blue whale calls to its best friends, the sound travels over one thousand miles through the deep ocean water!",
            "cta": "Did you know blue whales are bigger than all dinosaurs? Tell me below and subscribe!"
        },
        {
            "image_topic": "Giant squid",
            "scene_topics": ["Giant squid", "Architeuthis dux", "Deep sea squid"],
            "hook": "The giant squid has eyes the exact size of giant dinner plates!",
            "body": "Living thousands of feet below the surface in pitch black freezing water, the legendary giant squid hunts with eyes bigger than a human head! They have ten arms covered in sharp suction cups with serrated teeth, and they battle massive sperm whales in epic secret underwater wars that humans almost never get to see!",
            "cta": "Who do you think wins the fight: a sperm whale or a giant squid? Drop your vote in the comments!"
        },
        {
            "image_topic": "Anglerfish",
            "scene_topics": ["Deep sea anglerfish", "Lophiiformes", "Bioluminescence deep sea"],
            "hook": "The anglerfish carries a glowing neon fishing pole on its forehead!",
            "body": "In the deepest darkest part of the midnight ocean zone where sunlight never reaches, the female anglerfish grows a bioluminescent glowing lure right above her giant needle-sharp teeth! Curious little fish swim toward the magical glowing light, and snap! The anglerfish can swallow prey twice her own size!",
            "cta": "Would you ever go deep into the midnight ocean? Tell me below and subscribe for wild ocean facts!"
        },
        {
            "image_topic": "Immortal jellyfish",
            "scene_topics": ["Turritopsis dohrnii", "Jellyfish ocean", "Bioluminescent jellyfish"],
            "hook": "Did you know there is a real-life creature in the ocean that can live forever?",
            "body": "Meet the immortal jellyfish! Whenever this tiny ocean creature gets injured, sick, or old, it has a biological superpower. It can transform its cells all the way back into a tiny baby polyp, starting its life cycle over from the very beginning! It can repeat this time travel trick over and over, meaning it can theoretically never die!",
            "cta": "If you could hit rewind on your age, would you do it? Let me know in the comments and follow!"
        },
        {
            "image_topic": "Mimic octopus",
            "scene_topics": ["Thaumoctopus mimicus", "Mimic octopus", "Octopus camouflage"],
            "hook": "The mimic octopus can shape-shift into fifteen different venomous sea monsters!",
            "body": "This brilliant underwater illusionist does not just change its colors; it can completely change the shape of its body! If a hungry predator approaches, it flattens itself into a toxic flatfish, or stretches two arms out with black and white stripes to impersonate a deadly sea snake! It is the ultimate spy of the coral reef!",
            "cta": "What sea creature would you transform into if you were an octopus? Comment below and subscribe!"
        }
    ],
    "kids_stories": [
        {
            "image_topic": "Baby dinosaur cartoon",
            "scene_topics": ["Cute cartoon baby dinosaur", "Glowing forest night cartoon", "Baby dinosaur happy cartoon"],
            "hook": "Once upon a time, there was a tiny baby T-Rex named Leo who was afraid of the dark!",
            "body": "Every night when the moon came out, Leo hid behind his mama's giant tail. But one night, a magical glowing firefly landed on his little green nose. Leo giggled and followed the friendly light into the glowing jungle, discovering that the night was full of dancing stars and singing owls! Leo puffed out his little chest and roared his first proud roar!",
            "cta": "Have you ever been brave like little Leo? Tell me in the comments, and subscribe for cute bedtime adventures!"
        },
        {
            "image_topic": "Cute cartoon rabbit",
            "scene_topics": ["Cute cartoon rabbit meadow", "Cartoon rabbit and chipmunk", "Cute cartoon animals sharing"],
            "hook": "Barnaby the bunny found the biggest, crunchiest golden carrot in the whole enchanted meadow!",
            "body": "Barnaby wanted to eat the giant carrot all by himself. But as he sat down, he saw his best friend, a little shivering chipmunk who had no food. Barnaby smiled, snapped the giant carrot right in half, and shared! The chipmunk danced with joy, and Barnaby realized that sharing made his carrot taste twice as sweet!",
            "cta": "Who is your best friend that you love to share with? Drop their name below and follow for cute stories!"
        },
        {
            "image_topic": "Cute cartoon elephant",
            "scene_topics": ["Cute cartoon baby elephant jungle", "Cartoon monkey and elephant friends", "Happy cartoon elephant family"],
            "hook": "Little Pippin the baby elephant was chasing a purple butterfly and got lost in the deep jungle!",
            "body": "Pippin started to sniffle with giant teardrops, but high up in the coconut tree, Coco the clever monkey swung down with a bright banana! Coco climbed onto Pippin's big floppy ears and whistled to the treetops, spotting Pippin's mama by the sparkling river. Together, they skipped back to the herd singing a cheerful jungle song!",
            "cta": "Would you want a friendly monkey friend to guide you? Comment below and subscribe for more stories!"
        },
        {
            "image_topic": "Cute cartoon bear",
            "scene_topics": ["Cute cartoon bear forest", "Cartoon bees and honeycomb", "Sleeping cute cartoon bear"],
            "hook": "Barnaby the fluffy brown bear woke up with a giant tummy rumble, but his honey pot was completely empty!",
            "body": "He tiptoed through the whispering pine forest asking the chattering squirrels and singing bluebirds for help. The friendly bees saw how polite Barnaby was, so they gathered golden wildflowers and poured fresh sweet honey right into his acorn cup! With a full belly and a happy heart, Barnaby curled up for the coziest winter nap.",
            "cta": "What is your favorite bedtime snack? Let me know below and subscribe for cozy tales!"
        },
        {
            "image_topic": "Glowing star galaxy cartoon",
            "scene_topics": ["Cute cartoon glowing star", "Glowing ocean waves night cartoon", "Dolphin jumping starry night cartoon"],
            "hook": "Twinkle was the smallest baby star in the galaxy, and every night, she dreamed of touching the ocean!",
            "body": "With a magical whoosh, Twinkle slid down a silver rainbow beam to Earth. She gently touched the calm ocean waves, and the water began to sparkle with thousands of glowing bioluminescent lights! The dolphins leapt through the glowing sea to greet her. When it was time to go home, the ocean waves lifted Twinkle right back to the starry sky.",
            "cta": "Make a wish on Twinkle the little star right now! Double tap and subscribe for magical stories!"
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

    def generate_script(self, niche="kids_animals", custom_topic=None, topic_index=None):
        if niche not in SUPPORTED_NICHES:
            niche = "kids_animals"

        pool = VIRAL_DATABASE.get(niche, VIRAL_DATABASE["kids_animals"])
        if custom_topic:
            matched = [item for item in pool if custom_topic.lower() in item.get("image_topic", "").lower()]
            if matched:
                chosen = matched[0]
            else:
                chosen = random.choice(pool)
        elif topic_index is not None and 0 <= topic_index < len(pool):
            chosen = pool[topic_index]
        else:
            chosen = random.choice(pool)

        full_text = f"{chosen['hook']} {chosen['body']} {chosen['cta']}"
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
            "image_topic": chosen.get("image_topic", "Animal"),
            "scene_topics": chosen.get("scene_topics", [])
        }
