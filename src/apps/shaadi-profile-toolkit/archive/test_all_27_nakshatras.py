# Test all 27 Nakshatras for maximum theoretical score with Pradeep (Meen, Uttara Bhadrapada)

# Let's inspect the 44 profiles that scored 33.0 in Shaadi's database!
# What Nakshatra and Rashi do they have?

import json

with open('/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/candidates_above_31_gunas.json') as f:
    cands = json.load(f)

# Let's see the score breakdown and their astro details if available
p33 = [c for c in cands if c.get('score') == 33.0]
print(f"Total profiles scoring 33.0: {len(p33)}")

# We know Sharada Ns is:
# Groom: Meen Rashi, Uttara Bhadrapada Nakshatra
# Bride (Sharada Ns): Meen Rashi, Revati Nakshatra
# Breakdown:
# Varna: 1/1
# Vashya: 2/2
# Tara: 3/3
# Yoni: 2/4 (Revati is Elephant, Uttara Bhadrapada is Cow -> Neutral = 2/4)
# Maitri: 5/5 (Both Meen -> Jupiter/Jupiter = 5/5)
# Gana: 5/6 (Deva & Manushya = 5/6)
# Bhakoot: 7/7 (Both Meen -> Same Rashi = 7/7)
# Nadi: 8/8 (Uttara Bhadrapada is Madhya, Revati is Antya = 8/8)
# Total: 1 + 2 + 3 + 2 + 5 + 5 + 7 + 8 = 33.0 / 36!

print("\nRevati + Uttara Bhadrapada (Both Meen):")
print("1 + 2 + 3 + 2 + 5 + 5 + 7 + 8 = 33.0 / 36")

# What if Bride has:
# Friendly Yoni (3/4) instead of 2/4?
# Friendly Yonis for Cow:
# Friends of Cow: Elephant (Revati, Bharani) is actually considered Neutral (2/4) or Friendly? Shaadi gives 2/4.
# Who gives 3/4 or 4/4?
# If friendly gives 3/4 (+1 point -> 34), but what happens to Maitri/Bhakoot/Nadi?
