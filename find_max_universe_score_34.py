# Universal Ashtakoot Milan Engine: Find the absolute maximum score achievable by ANY two humans in Vedic astrology

# 27 Nakshatras data: (Name, Gana, Yoni, Nadi, Rashi, Lord, Varna, Vashya)
# Gana: 1=Deva, 2=Manushya, 3=Rakshasa
# Nadi: 1=Aadi, 2=Madhya, 3=Antya
# Varna: 4=Brahmin (Water: Cancer, Scorpio, Pisces), 3=Kshatriya (Fire: Aries, Leo, Sag), 2=Vaishya (Earth: Taurus, Virgo, Cap), 1=Shudra (Air: Gemini, Libra, Aquar)

# Let's run a full unconstrained calculation and track the max score found across ALL combinations:

nakshatras_full = [
    ("Ashwini", 1, "Horse", 1, "Aries", "Mars", 3, "Chatushpada", 0),
    ("Bharani", 2, "Elephant", 2, "Aries", "Mars", 3, "Chatushpada", 1),
    ("Krittika_1", 3, "Sheep", 3, "Aries", "Mars", 3, "Chatushpada", 2),
    ("Krittika_2", 3, "Sheep", 3, "Taurus", "Venus", 2, "Chatushpada", 2),
    ("Rohini", 2, "Serpent", 3, "Taurus", "Venus", 2, "Chatushpada", 3),
    ("Mrigashira_1", 1, "Serpent", 2, "Taurus", "Venus", 2, "Chatushpada", 4),
    ("Mrigashira_2", 1, "Serpent", 2, "Gemini", "Mercury", 1, "Nara", 4),
    ("Ardra", 2, "Dog", 1, "Gemini", "Mercury", 1, "Nara", 5),
    ("Punarvasu_1", 1, "Cat", 1, "Gemini", "Mercury", 1, "Nara", 6),
    ("Punarvasu_2", 1, "Cat", 1, "Cancer", "Moon", 4, "Jalachara", 6),
    ("Pushya", 1, "Sheep", 2, "Cancer", "Moon", 4, "Jalachara", 7),
    ("Ashlesha", 3, "Cat", 3, "Cancer", "Moon", 4, "Jalachara", 8),
    ("Magha", 3, "Rat", 3, "Leo", "Sun", 3, "Vanachara", 9),
    ("Purva_Phalguni", 2, "Rat", 2, "Leo", "Sun", 3, "Vanachara", 10),
    ("Uttara_Phalguni_1", 2, "Cow", 1, "Leo", "Sun", 3, "Vanachara", 11),
    ("Uttara_Phalguni_2", 2, "Cow", 1, "Virgo", "Mercury", 2, "Nara", 11),
    ("Hasta", 1, "Buffalo", 1, "Virgo", "Mercury", 2, "Nara", 12),
    ("Chitra_1", 3, "Tiger", 2, "Virgo", "Mercury", 2, "Nara", 13),
    ("Chitra_2", 3, "Tiger", 2, "Libra", "Venus", 1, "Nara", 13),
    ("Swati", 1, "Buffalo", 3, "Libra", "Venus", 1, "Nara", 14),
    ("Vishakha_1", 3, "Tiger", 3, "Libra", "Venus", 1, "Nara", 15),
    ("Vishakha_2", 3, "Tiger", 3, "Scorpio", "Mars", 4, "Keeta", 15),
    ("Anuradha", 1, "Deer", 2, "Scorpio", "Mars", 4, "Keeta", 16),
    ("Jyeshtha", 3, "Deer", 1, "Scorpio", "Mars", 4, "Keeta", 17),
    ("Mula", 3, "Dog", 1, "Sagittarius", "Jupiter", 3, "Chatushpada", 18),
    ("Purva_Ashadha", 2, "Monkey", 2, "Sagittarius", "Jupiter", 3, "Chatushpada", 19),
    ("Uttara_Ashadha_1", 2, "Mongoose", 3, "Sagittarius", "Jupiter", 3, "Chatushpada", 20),
    ("Uttara_Ashadha_2", 2, "Mongoose", 3, "Capricorn", "Saturn", 2, "Chatushpada", 20),
    ("Shravana", 1, "Monkey", 3, "Capricorn", "Saturn", 2, "Chatushpada", 21),
    ("Dhanishta_1", 3, "Lion", 2, "Capricorn", "Saturn", 2, "Chatushpada", 22),
    ("Dhanishta_2", 3, "Lion", 2, "Aquarius", "Saturn", 1, "Nara", 22),
    ("Shatabhisha", 3, "Horse", 1, "Aquarius", "Saturn", 1, "Nara", 23),
    ("Purva_Bhadra_1", 2, "Lion", 1, "Aquarius", "Saturn", 1, "Nara", 24),
    ("Purva_Bhadra_2", 2, "Lion", 1, "Pisces", "Jupiter", 4, "Jalachara", 24),
    ("Uttara_Bhadra", 2, "Cow", 2, "Pisces", "Jupiter", 4, "Jalachara", 25),
    ("Revati", 1, "Elephant", 3, "Pisces", "Jupiter", 4, "Jalachara", 26)
]

# Rashi indexes for Bhakoot
rashi_idx = {
    "Aries": 0, "Taurus": 1, "Gemini": 2, "Cancer": 3, "Leo": 4, "Virgo": 5,
    "Libra": 6, "Scorpio": 7, "Sagittarius": 8, "Capricorn": 9, "Aquarius": 10, "Pisces": 11
}

# Yoni friendship matrix:
# Same=4, Friend=3, Neutral=2, Enemy=1, Sworn Enemy=0
# Sworn enemy pairs: (Horse, Buffalo), (Elephant, Lion), (Sheep, Monkey), (Serpent, Mongoose), (Dog, Deer), (Cat, Rat), (Cow, Tiger)
enemies = {
    ("Horse", "Buffalo"), ("Buffalo", "Horse"),
    ("Elephant", "Lion"), ("Lion", "Elephant"),
    ("Sheep", "Monkey"), ("Monkey", "Sheep"),
    ("Serpent", "Mongoose"), ("Mongoose", "Serpent"),
    ("Dog", "Deer"), ("Deer", "Dog"),
    ("Cat", "Rat"), ("Rat", "Cat"),
    ("Cow", "Tiger"), ("Tiger", "Cow")
}

def get_yoni_score(y1, y2):
    if y1 == y2: return 4
    if (y1, y2) in enemies: return 0
    # Classical intermediate tables:
    return 2

# Graha Maitri table
graha_maitri = {
    "Sun": {"Sun": 5, "Moon": 5, "Mars": 5, "Jupiter": 5, "Mercury": 4, "Saturn": 0, "Venus": 0},
    "Moon": {"Sun": 5, "Moon": 5, "Mercury": 5, "Mars": 4, "Jupiter": 4, "Venus": 4, "Saturn": 4},
    "Mars": {"Sun": 5, "Moon": 5, "Jupiter": 5, "Venus": 3, "Saturn": 3, "Mercury": 1},
    "Mercury": {"Sun": 5, "Venus": 5, "Moon": 1, "Mars": 3, "Jupiter": 3, "Saturn": 4},
    "Jupiter": {"Sun": 5, "Moon": 5, "Mars": 5, "Jupiter": 5, "Saturn": 3, "Mercury": 1, "Venus": 0.5},
    "Venus": {"Mercury": 5, "Saturn": 5, "Mars": 3, "Jupiter": 3, "Sun": 0, "Moon": 1},
    "Saturn": {"Mercury": 5, "Venus": 5, "Jupiter": 3, "Sun": 0, "Moon": 0, "Mars": 1, "Saturn": 5}
}

max_found = 0
top_couples = []

for g in nakshatras_full:
    g_name, g_gana, g_yoni, g_nadi, g_rashi, g_lord, g_varna, g_vashya, g_idx = g
    for b in nakshatras_full:
        b_name, b_gana, b_yoni, b_nadi, b_rashi, b_lord, b_varna, b_vashya, b_idx = b
        
        # 1. Varna (1)
        varna = 1 if g_varna >= b_varna else 0
        
        # 2. Vashya (2)
        vashya = 2 if g_vashya == b_vashya else 1 if (g_vashya == "Chatushpada" and b_vashya == "Nara") else 0
        
        # 3. Tara (3)
        d1 = (b_idx - g_idx) % 27
        d2 = (g_idx - b_idx) % 27
        t1 = d1 % 9
        t2 = d2 % 9
        bad = {3, 5, 7} # Vipat, Pratyak, Vadha
        if t1 not in bad and t2 not in bad:
            tara = 3
        elif t1 not in bad or t2 not in bad:
            tara = 1.5
        else:
            tara = 0
            
        # 4. Yoni (4)
        yoni = get_yoni_score(g_yoni, b_yoni)
        
        # 5. Maitri (5)
        maitri = graha_maitri.get(g_lord, {}).get(b_lord, 0)
        
        # 6. Gana (6)
        if g_gana == b_gana:
            gana = 6
        elif (g_gana == 1 and b_gana == 2) or (g_gana == 2 and b_gana == 1):
            gana = 5
        elif g_gana == 1 and b_gana == 3:
            gana = 1
        else:
            gana = 0
            
        # 7. Bhakoot (7)
        r_diff = (rashi_idx[b_rashi] - rashi_idx[g_rashi]) % 12
        # 2/12 (diff=1, 11), 6/8 (diff=5, 7), 9/5 (diff=4, 8)
        if r_diff in [1, 11, 5, 7, 4, 8]:
            bhakoot = 0
        else:
            bhakoot = 7
            
        # 8. Nadi (8)
        nadi = 0 if g_nadi == b_nadi else 8
        
        total = varna + vashya + tara + yoni + maitri + gana + bhakoot + nadi
        if total > max_found:
            max_found = total
        if total >= 33.5:
            top_couples.append((g_name, g_rashi, b_name, b_rashi, total))

print(f"Absolute Max Score Found Across Entire Zodiac: {max_found} / 36")
print(f"Total combinations scoring >= 35: {len(top_couples)}")
for c in top_couples[:10]:
    print(f"Groom: {c[0]} ({c[1]}) + Bride: {c[2]} ({c[3]}) = {c[4]} Gunas")
