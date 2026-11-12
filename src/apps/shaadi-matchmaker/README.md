# Shaadi Matchmaker

> **33 Guna Compatibility Matchmaking App for Shaadi.com Profiles**

## Overview

The Shaadi Matchmaker is a web application that uses **33 Guna (astrological compatibility) matching** to help find suitable life partners based on traditional Vedic astrology principles alongside modern profile data.

## Features

- **33 Guna Matching**: Comprehensive compatibility scoring across 8 categories of astrological and personal characteristics
- **Astro Intelligence**: Nakshatra, Rasi, and Manglik compatibility filters
- **Profile Filtering**: Income, location, community, and age range filtering
- **WhatsApp Integration**: Direct chat with matches
- **Responsive Design**: Works mobile and desktop

## How It Works

The 33 Guna system evaluates compatibility across these dimensions:

| Category | Points |
|----------|--------|
| Varna (Caste/Varna) | 1 |
| Vashya (Control/Attraction) | 2 |
| Tara (Longevity) | 3 |
| Yoni (Genetic Compatibility) | 4 |
| Graha Maitri (Mental Compatibility) | 5 |
| Gana (Temperament) | 6 |
| Bhakoot (Health/Wealth) | 7 |
| Nadi (Health/Progeny) | 8 |
| **Total** | **33** |

A match of **18+ gunas** is considered acceptable, **24+** is good, and **33/33** is ideal (perfect compatibility).

## Data Structure

Profile data is stored in JavaScript objects with these fields:
- `id`: Unique profile identifier
- `name`, `age`, `location`, `height`, `income`: Personal details
- `community`: Caste/Community affiliation
- `gunas`: Total guna match score (0-33)
- `nakshatra`, `rashi`: Vedic astrological positions
- `profession`: Occupation
- `whatsapp`: WhatsApp contact number
- `img`: Profile image URL

## Running locally

1. Open `index.html` in any modern browser
2. Adjust the minimum guna threshold using the slider/form
3. Click "Search Matches" to find compatible profiles
4. Click on any profile card to open WhatsApp chat

## Customization

To add your own profiles, edit the `sampleProfiles` array in `index.html` or replace it with data fetched from your lakehouse/API.