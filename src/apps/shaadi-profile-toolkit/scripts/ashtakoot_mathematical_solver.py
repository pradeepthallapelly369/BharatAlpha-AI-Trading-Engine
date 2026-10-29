# Comprehensive Vedic Ashtakoot Milan Exact Rules Engine

# Pradeep's Details:
# Moon Sign: Pisces (Meena)
# Moon Lord: Jupiter (Guru)
# Nakshatra: Uttara Bhadrapada (26)
# Gana: Manushya (Human)
# Yoni: Cow (Gau) - Female Cow
# Nadi: Madhya (Middle)
# Varna: Brahmin (Water signs: Cancer, Scorpio, Pisces)
# Vashya: Jalachara (Water dwellers: Cancer, Capricorn 2nd half, Pisces)

# 27 Nakshatras details:
# (Name, Gana, Nadi, Yoni, Rashi list with lords)
# Gana: Deva=1, Manushya=2, Rakshasa=3
# Nadi: Aadi=1, Madhya=2, Antya=3
# Yoni animals: 
# Horse: Ashwini, Shatabhisha
# Elephant: Bharani, Revati
# Sheep/Goat: Krittika, Pushya
# Serpent: Rohini, Mrigashira
# Dog: Ardra, Mula
# Cat: Punarvasu, Ashlesha
# Rat: Magha, Purva Phalguni
# Cow: Uttara Phalguni, Uttara Bhadrapada
# Buffalo: Hasta, Swati
# Tiger: Chitra, Vishakha
# Deer/Hare: Anuradha, Jyeshtha
# Monkey: Purva Ashadha, Shravana
# Mongoose: Uttara Ashadha
# Lion: Dhanishta, Purva Bhadrapada

# Let's check:
# 1. VARNA (Max 1):
# Pradeep is Brahmin (highest). So ANY bride gives 1/1 Varna!

# 2. VASHYA (Max 2):
# Pradeep is Jalachara (Pisces).
# For 2/2 Vashya: Bride must also be Jalachara (Pisces, Cancer, or 2nd half of Capricorn).
# If other signs: 1 or 0.5 or 0 points.

# 3. TARA (Max 3):
# Count from Bride to Groom % 9:
# Count from Groom to Bride % 9:
# If both counts are odd (excluding 1, 3, 5, 7 in certain ways):
# Subha Tara = 3, 5, 7 is inauspicious. 1, 2, 4, 6, 8, 9 is auspicious.
# If both auspicious -> 3/3. If one auspicious -> 1.5. If both inauspicious -> 0.

# 4. YONI (Max 4):
# Pradeep Yoni is Cow.
# Same Yoni (Cow) = 4 points!
# Friendly Yoni = 3 points.
# Neutral Yoni = 2 points.
# Enemy Yoni (Tiger is sworn enemy of Cow!) = 0 points.
# Who has Cow Yoni? ONLY Uttara Phalguni and Uttara Bhadrapada!

# 5. GRAHA MAITRI (Max 5):
# Pradeep Lord is Jupiter.
# Friends of Jupiter: Sun (Leo), Moon (Cancer), Mars (Aries, Scorpio).
# Neutral: Saturn (Capricorn, Aquarius).
# Enemies: Mercury (Gemini, Virgo), Venus (Taurus, Libra).
# Both same lord (Jupiter/Jupiter -> Pisces, Sagittarius) = 5/5!
# One friend, one friend = 5/5 (e.g. Jupiter & Moon -> Pisces & Cancer, or Jupiter & Sun -> Pisces & Leo, or Jupiter & Mars -> Pisces & Aries/Scorpio).

# 6. GANA (Max 6):
# Pradeep is Manushya.
# Both Manushya = 6/6!
# Groom Manushya, Bride Deva = 5/6 or 6/6 (Deva-Manushya is auspicious, Shaadi gives 5/6).
# Groom Manushya, Bride Rakshasa = 0/6!

# 7. BHAKOOT (Max 7):
# 1/1 (Same Rashi) = 7/7!
# 3/11 (Trine/Hex) = 7/7! (Pisces & Taurus, Pisces & Capricorn)
# 4/10 (Square) = 7/7! (Pisces & Gemini, Pisces & Sagittarius)
# 7/7 (Opposite) = 7/7! (Pisces & Virgo)
# 2/12 (Dwirdwadashe) = 0/7! (Pisces & Aries, Pisces & Aquarius)
# 6/8 (Shadashtaka) = 0/7! (Pisces & Leo, Pisces & Libra)
# 9/5 (Navapanchama) = 0/7! (Pisces & Cancer, Pisces & Scorpio)

# 8. NADI (Max 8):
# Pradeep is Madhya Nadi (Uttara Bhadrapada).
# If Bride is Madhya Nadi -> 0/8 (NADI DOSHA)!
# If Bride is Aadi or Antya Nadi -> 8/8!

print("="*60)
print("CHECKING FOR 36/36 COMBINATIONS:")
print("="*60)

# To get 4/4 Yoni:
# Bride must have COW Yoni!
# The ONLY two Nakshatras with Cow Yoni are:
# 1. Uttara Phalguni
# 2. Uttara Bhadrapada

# Case 1: Bride is Uttara Bhadrapada (Same Nakshatra as Pradeep)
# Nadi of Uttara Bhadrapada is MADHYA.
# Pradeep is MADHYA.
# Madhya + Madhya = NADI DOSHA = 0/8!
# So Uttara Bhadrapada CAN NEVER BE 36/36 (Max is 28).

# Case 2: Bride is Uttara Phalguni
# Nadi of Uttara Phalguni is AADI (1).
# Pradeep is MADHYA (2).
# Aadi + Madhya = NO NADI DOSHA -> Nadi = 8/8!
# Yoni = Cow + Cow = 4/4!
# Gana = Manushya + Manushya = 6/6!
# Varna = Brahmin (Pradeep) -> 1/1!
# Now, what about Rashi and Bhakoot for Uttara Phalguni?
# Uttara Phalguni has 4 Padas:
# Pada 1 falls in LEO (Simha).
# Padas 2, 3, 4 fall in VIRGO (Kanya).

# If Bride's Moon is in LEO (Simha - Pada 1):
# Rashi relation: Pisces (12) and Leo (5).
# Count from Pisces to Leo = 6! Count from Leo to Pisces = 8!
# This is SHADASHTAKA (6/8)!
# BHAKOOT SCORE = 0 / 7!
# Furthermore, Lord of Leo is Sun, Lord of Pisces is Jupiter (Mutual Friends = 5/5 Maitri).
# But Bhakoot = 0! So Total drops by 7 points! (Max 29).

# If Bride's Moon is in VIRGO (Kanya - Padas 2, 3, 4):
# Rashi relation: Pisces (12) and Virgo (6).
# Count = 7 / 7 (Samasaptaka)!
# BHAKOOT SCORE = 7 / 7!
# BUT what about Graha Maitri between Jupiter (Pisces) and Mercury (Virgo)?
# Lord of Virgo is Mercury (Budha).
# To Jupiter, Mercury is an ENEMY. To Mercury, Jupiter is NEUTRAL.
# Graha Maitri score between Jupiter and Mercury is:
# Neutral + Enemy = 1.0 or 0.5 out of 5!
# It LOSES 4 POINTS in Graha Maitri!
# And what about Tara?
# From Uttara Phalguni (12) to Uttara Bhadrapada (26):
# Distance = (26 - 12) = 14 -> 14 % 9 = 5 (Pratyak Tara - Inauspicious!).
# Tara loses 1.5 or 3 points!

print("Conclusion on Cow Yoni: It is mathematically IMPOSSIBLE to get 36/36 with Cow Yoni because of Bhakoot/Maitri/Tara conflict!")
