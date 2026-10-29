# Universal Ashtakoot Milan Engine: Find ANY couple combination that gets 36/36

# 27 Nakshatras data: (Name, Lord, Gana (1=Deva, 2=Manushya, 3=Rakshasa), Yoni, Nadi (1=Aadi, 2=Madhya, 3=Antya), Default_Padas)
# Yoni animals: 1:Horse, 2:Elephant, 3:Sheep, 4:Serpent, 5:Dog, 6:Cat, 7:Rat, 8:Cow, 9:Buffalo, 10:Tiger, 11:Hare, 12:Monkey, 13:Mongoose, 14:Lion

nakshatras_db = [
    # (Name, Gana, Yoni, Nadi, [(Rashi, Lord, Varna, Vashya)])
    ("Ashwini", 1, 1, 1, [(0, "Mars", 1, "Chatushpada")]), # Mesha
    ("Bharani", 2, 2, 2, [(0, "Mars", 1, "Chatushpada")]), # Mesha
    ("Krittika_Mesha", 3, 3, 3, [(0, "Mars", 1, "Chatushpada")]),
    ("Krittika_Vrish", 3, 3, 3, [(1, "Venus", 2, "Chatushpada")]),
    ("Rohini", 2, 4, 3, [(1, "Venus", 2, "Chatushpada")]),
    ("Mrigashira_Vrish", 1, 4, 2, [(1, "Venus", 2, "Chatushpada")]),
    ("Mrigashira_Mith", 1, 4, 2, [(2, "Mercury", 3, "Nara")]),
    ("Ardra", 2, 5, 1, [(2, "Mercury", 3, "Nara")]),
    ("Punarvasu_Mith", 1, 6, 1, [(2, "Mercury", 3, "Nara")]),
    ("Punarvasu_Karka", 1, 6, 1, [(3, "Moon", 4, "Jalachara")]),
    ("Pushya", 1, 3, 2, [(3, "Moon", 4, "Jalachara")]),
    ("Ashlesha", 3, 6, 3, [(3, "Moon", 4, "Jalachara")]),
    ("Magha", 3, 7, 3, [(4, "Sun", 1, "Vanachara")]), # Simha
    ("Purva_Phalguni", 2, 7, 2, [(4, "Sun", 1, "Vanachara")]),
    ("Uttara_Phalguni_Simha", 2, 8, 1, [(4, "Sun", 1, "Vanachara")]),
    ("Uttara_Phalguni_Kanya", 2, 8, 1, [(5, "Mercury", 2, "Nara")]),
    ("Hasta", 1, 9, 1, [(5, "Mercury", 2, "Nara")]),
    ("Chitra_Kanya", 3, 10, 2, [(5, "Mercury", 2, "Nara")]),
    ("Chitra_Tula", 3, 10, 2, [(6, "Venus", 3, "Nara")]),
    ("Swati", 1, 9, 3, [(6, "Venus", 3, "Nara")]),
    ("Vishakha_Tula", 3, 10, 3, [(6, "Venus", 3, "Nara")]),
    ("Vishakha_Vrisch", 3, 10, 3, [(7, "Mars", 4, "Keeta")]),
    ("Anuradha", 1, 11, 2, [(7, "Mars", 4, "Keeta")]),
    ("Jyeshtha", 3, 11, 1, [(7, "Mars", 4, "Keeta")]),
    ("Mula", 3, 5, 1, [(8, "Jupiter", 1, "Chatushpada")]), # Dhanu
    ("Purva_Ashadha", 2, 12, 2, [(8, "Jupiter", 1, "Chatushpada")]),
    ("Uttara_Ashadha_Dhanu", 2, 13, 3, [(8, "Jupiter", 1, "Chatushpada")]),
    ("Uttara_Ashadha_Makara", 2, 13, 3, [(9, "Saturn", 2, "Chatushpada")]),
    ("Shravana", 1, 12, 3, [(9, "Saturn", 2, "Chatushpada")]),
    ("Dhanishta_Makara", 3, 14, 2, [(9, "Saturn", 2, "Chatushpada")]),
    ("Dhanishta_Kumbha", 3, 14, 2, [(10, "Saturn", 3, "Nara")]),
    ("Shatabhisha", 3, 1, 1, [(10, "Saturn", 3, "Nara")]),
    ("Purva_Bhadra_Kumbha", 2, 14, 1, [(10, "Saturn", 3, "Nara")]),
    ("Purva_Bhadra_Meena", 2, 14, 1, [(11, "Jupiter", 4, "Jalachara")]),
    ("Uttara_Bhadrapada", 2, 8, 2, [(11, "Jupiter", 4, "Jalachara")]),
    ("Revati", 1, 2, 3, [(11, "Jupiter", 4, "Jalachara")])
]

# Planetary friendship table (Graha Maitri):
# Friends: 5 pts, Friend-Neutral: 4 pts, Neutral-Neutral: 3 pts, Friend-Enemy: 1 pt, Neutral-Enemy: 0.5 pt, Enemy-Enemy: 0 pt
friendships = {
    "Sun": {"Sun": 5, "Moon": 5, "Mars": 5, "Jupiter": 5, "Mercury": 4, "Saturn": 0, "Venus": 0},
    "Moon": {"Sun": 5, "Moon": 5, "Mercury": 5, "Mars": 4, "Jupiter": 4, "Venus": 4, "Saturn": 4},
    "Mars": {"Sun": 5, "Moon": 5, "Jupiter": 5, "Venus": 3, "Saturn": 3, "Mercury": 1},
    "Mercury": {"Sun": 5, "Venus": 5, "Moon": 1, "Mars": 3, "Jupiter": 3, "Saturn": 4},
    "Jupiter": {"Sun": 5, "Moon": 5, "Mars": 5, "Jupiter": 5, "Saturn": 3, "Mercury": 1, "Venus": 0.5},
    "Venus": {"Mercury": 5, "Saturn": 5, "Mars": 3, "Jupiter": 3, "Sun": 0, "Moon": 1},
    "Saturn": {"Mercury": 5, "Venus": 5, "Jupiter": 3, "Sun": 0, "Moon": 0, "Mars": 1, "Saturn": 5}
}

perfect_matches = []

for g_idx, groom in enumerate(nakshatras_db):
    g_name, g_gana, g_yoni, g_nadi, g_padas = groom
    g_rashi, g_lord, g_varna, g_vashya = g_padas[0]
    
    for b_idx, bride in enumerate(nakshatras_db):
        b_name, b_gana, b_yoni, b_nadi, b_padas = bride
        b_rashi, b_lord, b_varna, b_vashya = b_padas[0]
        
        # 1. Varna (Max 1)
        varna_score = 1 if g_varna >= b_varna else 0
        if varna_score != 1: continue
        
        # 2. Vashya (Max 2)
        vashya_score = 2 if g_vashya == b_vashya else (1 if (g_vashya == "Chatushpada" and b_vashya == "Nara") else 0)
        if vashya_score != 2: continue
        
        # 3. Yoni (Max 4): Must be same Yoni animal!
        if g_yoni != b_yoni: continue
        yoni_score = 4
        
        # 4. Gana (Max 6): Both Deva, or Both Manushya
        if g_gana == b_gana:
            gana_score = 6
        elif g_gana == 1 and b_gana == 2:
            gana_score = 6
        else:
            continue
            
        # 5. Nadi (Max 8): Must NOT have same Nadi!
        if g_nadi == b_nadi: continue
        nadi_score = 8
        
        # 6. Bhakoot (Max 7):
        diff = (b_rashi - g_rashi) % 12
        # 1/1, 3/11, 4/10, 7/7
        if diff in [0, 2, 3, 6, 8, 9, 10]: # 1/1, 3/11, 4/10, 7/7
            # Avoid 2/12 (diff=1 or 11), 6/8 (diff=5 or 7), 9/5 (diff=4 or 8)
            if diff in [1, 11, 5, 7, 4]:
                continue
            bhakoot_score = 7
        else:
            continue
            
        # 7. Graha Maitri (Max 5):
        maitri_score = friendships.get(g_lord, {}).get(b_lord, 0)
        if maitri_score != 5: continue
        
        # 8. Tara (Max 3):
        # Base nakshatra index
        # Groom nakshatra index g_base
        g_base = int(g_idx) # approx
        b_base = int(b_idx)
        d1 = (b_base - g_base) % 27
        d2 = (g_base - b_base) % 27
        t1 = d1 % 9
        t2 = d2 % 9
        # Auspicious: 1 (Janma), 2 (Sampat), 4 (Kshema), 6 (Sadhana), 8 (Mitra), 0 (Param Mitra)
        # Inauspicious: 3 (Vipat), 5 (Pratyak), 7 (Vadha)
        if t1 in [3, 5, 7] or t2 in [3, 5, 7]:
            continue
        tara_score = 3
        
        total = varna_score + vashya_score + tara_score + yoni_score + maitri_score + gana_score + bhakoot_score + nadi_score
        if total == 36:
            perfect_matches.append((g_name, g_lord, b_name, b_lord, total))

print(f"Total 36/36 pairings discovered across all zodiac combinations: {len(perfect_matches)}")
for p in perfect_matches[:10]:
    print(f"Groom: {p[0]} ({p[1]}) + Bride: {p[2]} ({p[3]}) = {p[4]}/36 Gunas!")
