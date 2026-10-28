# Vedic Ashtakoot Milan Simulator for Pradeep (Meen Rashi, Uttara Bhadrapada Nakshatra)

# Pradeep's Astro Details:
# Rashi: Pisces (Meen) -> Lord: Jupiter, Varna: Brahmin (4), Vashya: Jalachara (Water)
# Nakshatra: Uttara Bhadrapada -> Index: 26, Gana: Manushya (2), Nadi: Madhya (2), Yoni: Cow (10)

# 27 Nakshatras
nakshatras = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu",
    "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta",
    "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha",
    "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati"
]

# Gana: 1=Deva, 2=Manushya, 3=Rakshasa
gana_map = {
    "Ashwini": 1, "Bharani": 2, "Krittika": 3, "Rohini": 2, "Mrigashira": 1, "Ardra": 2,
    "Punarvasu": 1, "Pushya": 1, "Ashlesha": 3, "Magha": 3, "Purva Phalguni": 2,
    "Uttara Phalguni": 2, "Hasta": 1, "Chitra": 3, "Swati": 1, "Vishakha": 3,
    "Anuradha": 1, "Jyeshtha": 3, "Mula": 3, "Purva Ashadha": 2, "Uttara Ashadha": 2,
    "Shravana": 1, "Dhanishta": 3, "Shatabhisha": 3, "Purva Bhadrapada": 2,
    "Uttara Bhadrapada": 2, "Revati": 1
}

# Nadi: 1=Aadi, 2=Madhya, 3=Antya
nadi_map = {
    "Ashwini": 1, "Bharani": 2, "Krittika": 3, "Rohini": 3, "Mrigashira": 2, "Ardra": 1,
    "Punarvasu": 1, "Pushya": 2, "Ashlesha": 3, "Magha": 3, "Purva Phalguni": 2,
    "Uttara Phalguni": 1, "Hasta": 1, "Chitra": 2, "Swati": 3, "Vishakha": 3,
    "Anuradha": 2, "Jyeshtha": 1, "Mula": 1, "Purva Ashadha": 2, "Uttara Ashadha": 3,
    "Shravana": 3, "Dhanishta": 2, "Shatabhisha": 1, "Purva Bhadrapada": 1,
    "Uttara Bhadrapada": 2, "Revati": 3
}

# Yoni: Horse, Elephant, Sheep, Serpent, Dog, Cat, Rat, Cow, Buffalo, Tiger, Hare, Monkey, Mongoose, Lion
# Cow = 8. Nakshatras with Cow Yoni: Uttara Phalguni, Uttara Bhadrapada
yoni_map = {
    "Uttara Phalguni": "Cow", "Uttara Bhadrapada": "Cow"
}

# Notice: ONLY Uttara Phalguni and Uttara Bhadrapada have Cow Yoni!
# For 4/4 Yoni score:
# Same Yoni = 4 points.
# If bride is Uttara Bhadrapada -> SAME NAKSHATRA! But wait: Both Uttara Bhadrapada = Madhya Nadi -> Nadi score = 0 (Nadi Dosha)!
# If bride is Uttara Phalguni:
# Uttara Phalguni Nadi = Aadi (1)! Pradeep Nadi = Madhya (2)! -> Nadi score = 8/8!
# Uttara Phalguni Yoni = Cow! Pradeep Yoni = Cow! -> Yoni score = 4/4!
# Uttara Phalguni Gana = Manushya (2)! Pradeep Gana = Manushya (2)! -> Gana score = 6/6!

print("Testing Uttara Phalguni with Pradeep (Uttara Bhadrapada, Meen):")
print("Uttara Phalguni padas fall into Leo (Simha, Pada 1) and Virgo (Kanya, Pada 2,3,4).")

# Let's check Tara between Uttara Phalguni and Uttara Bhadrapada:
# Index difference:
# Groom = 26 (Uttara Bhadrapada), Bride = 12 (Uttara Phalguni)
# From bride to groom: (26 - 12) = 14. 14 % 9 = 5 (Pratyak Tara - 0 points!)
# From groom to bride: (12 - 26) % 27 = 13. 13 % 9 = 4 (Kshema Tara - 3 points)
