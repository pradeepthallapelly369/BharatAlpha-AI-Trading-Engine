import json

# Pradeep's Chart:
# Rashi: Pisces (Meen) -> Lord: Jupiter, Varna: Brahmin, Vashya: Jalachara
# Nakshatra: Uttara Bhadrapada (Index 26 in 1-based, 0-based 25)
# Gana: Manushya
# Yoni: Cow (Female)
# Nadi: Madhya

# 27 Nakshatras:
# 1. Ashwini: Mesha, Deva, Horse, Aadi
# 2. Bharani: Mesha, Manushya, Elephant, Madhya
# 3. Krittika: Mesha (P1) / Vrishabha (P2,3,4), Rakshasa, Sheep, Antya
# 4. Rohini: Vrishabha, Manushya, Serpent, Antya
# 5. Mrigashira: Vrishabha (P1,2) / Mithuna (P3,4), Deva, Serpent, Madhya
# 6. Ardra: Mithuna, Manushya, Dog, Aadi
# 7. Punarvasu: Mithuna (P1,2,3) / Karka (P4), Deva, Cat, Aadi
# 8. Pushya: Karka, Deva, Sheep, Madhya
# 9. Ashlesha: Karka, Rakshasa, Cat, Antya
# 10. Magha: Simha, Rakshasa, Rat, Antya
# 11. Purva Phalguni: Simha, Manushya, Rat, Madhya
# 12. Uttara Phalguni: Simha (P1) / Kanya (P2,3,4), Manushya, Cow, Aadi
# 13. Hasta: Kanya, Deva, Buffalo, Aadi
# 14. Chitra: Kanya (P1,2) / Tula (P3,4), Rakshasa, Tiger, Madhya
# 15. Swati: Tula, Deva, Buffalo, Antya
# 16. Vishakha: Tula (P1,2,3) / Vrischika (P4), Rakshasa, Tiger, Antya
# 17. Anuradha: Vrischika, Deva, Deer, Madhya
# 18. Jyeshtha: Vrischika, Rakshasa, Deer, Aadi
# 19. Mula: Dhanu, Rakshasa, Dog, Aadi
# 20. Purva Ashadha: Dhanu, Manushya, Monkey, Madhya
# 21. Uttara Ashadha: Dhanu (P1) / Makara (P2,3,4), Manushya, Mongoose, Antya
# 22. Shravana: Makara, Deva, Monkey, Antya
# 23. Dhanishta: Makara (P1,2) / Kumbha (P3,4), Rakshasa, Lion, Madhya
# 24. Shatabhisha: Kumbha, Rakshasa, Horse, Aadi
# 25. Purva Bhadrapada: Kumbha (P1,2,3) / Meena (P4), Manushya, Lion, Aadi
# 26. Uttara Bhadrapada: Meena, Manushya, Cow, Madhya (Pradeep)
# 27. Revati: Meena, Deva, Elephant, Antya

# Let's inspect the two candidates that scored 33.0 in Shaadi's official API:
# Candidate 1: Revati, Meena
# Varna: 1/1, Vashya: 2/2, Tara: 3/3, Yoni: 2/4, Maitri: 5/5, Gan: 5/6, Bhakoot: 7/7, Nadi: 8/8 = 33/36
# Candidate 2: Purva Bhadrapada (Pada 4), Meena
# Varna: 1/1, Vashya: 2/2, Tara: 3/3, Yoni: 1/4, Maitri: 5/5, Gan: 6/6, Bhakoot: 7/7, Nadi: 8/8 = 33/36

# Can ANY Nakshatra score MORE than 33 with Pradeep?
# To score 34: must gain +1 point (e.g. Yoni 3/4 or Gana 6/6 + Yoni 2/4)
# To score 35: must gain +2 points (e.g. Yoni 4/4 or Yoni 3/4 + Gana 6/6)
# To score 36: must gain +3 points (Yoni 4/4 + Gana 6/6)

# Let's examine:
# 1. CAN YONI BE 4/4?
# Only Cow Yoni gets 4/4 with Cow!
# Cow Yoni Nakshatras are: Uttara Phalguni, Uttara Bhadrapada.
# If Uttara Bhadrapada -> Both Madhya Nadi -> Nadi = 0/8! (Score drops by 8!)
# If Uttara Phalguni:
#   In Simha (Leo): Rashi is 6/8 from Meena -> Bhakoot = 0/7! (Score drops by 7!)
#   In Kanya (Virgo): Rashi is 7/7 from Meena (Bhakoot = 7/7).
#   BUT Lord of Virgo is Mercury. Lord of Meen is Jupiter.
#   Mercury is enemy to Jupiter -> Maitri drops from 5 to 1! (Loses 4 points!)
#   Tara: From U.Phalguni (12) to U.Bhadra (26) is distance 14. 14 % 9 = 5 (Pratyak Tara - inauspicious).
#   Tara loses points. Total score for U.Phalguni in Virgo is ~26.5, NOT 34+!

# 2. CAN YONI BE 3/4 (Friendly Yoni)?
# Friends of Cow in Yoni table:
# None! Cow has NO 'Mitra' (3-point) Yoni!
# In classical Yoni matching (Brihat Parashara Hora Shastra & Muhurtha Chintamani):
# Same Yoni = 4 points (Swakula)
# Mitra Yoni = 3 points
# Udaseena (Neutral) Yoni = 2 points
# Vairya (Inimical) Yoni = 1 point
# Shatru (Sworn Enemy) Yoni = 0 points (Cow vs Tiger)
# For Cow:
# Horse, Elephant, Goat, Serpent, Dog, Cat, Rat, Buffalo, Hare, Monkey, Mongoose, Lion are ALL Neutral (2 points) or Inimical (1 point) or Enemy (0 points)!
# Tiger is Enemy = 0 points.
# Elephant (Revati) is Neutral = 2 points!
# Lion (Purva Bhadrapada) is Inimical = 1 point!

print("Yoni Analysis complete.")
