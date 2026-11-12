#!/usr/bin/env python3
"""
Load shaadi profiles from lakehouse data for the Matchmaker app.
This script reads profile data and generates a JSON file that can be
consumed by the frontend matchmaker application.
"""

import json
import os
import re
from pathlib import Path


def extract_profiles_from_json(data_path, limit=None):
    """Extract profile data from the goud matrimony master JSON."""
    profiles = []

    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # The JSON seems to have a specific structure - navigate to profiles
    # Try different possible keys
    if isinstance(data, dict):
        # Check for profiles key or first level keys
        for key in data:
            if 'Profile_ID' in str(key) or 'Username' in str(key) or 'Name' in str(key):
                # This might be the right structure
                break

    # Try to find profile entries
    entries = data if isinstance(data, list) else []

    # If not a list at top level, search for it
    if not entries:
        for key, value in data.items():
            if isinstance(value, list) and value and isinstance(value[0], dict):
                if 'Profile_ID' in value[0] or 'Name' in value[0]:
                    entries = value
                    break

    profiles_count = 0
    for entry in entries:
        if profiles_count and profiles_count >= limit:
            break

        try:
            profile_id = entry.get('Profile_ID', entry.get('Profile ID', entry.get('profile_id', '')))
            name = entry.get('Name', entry.get('name', ''))
            age = entry.get('Age', entry.get('age', ''))
            height = entry.get('Height', entry.get('height', ''))
            location = entry.get('Location', entry.get('location', ''))
            caste = entry.get('Caste', entry.get('caste', ''))
            about_me = entry.get('About_Me', entry.get('about_me', ''))
            diet = entry.get('Diet', entry.get('diet', ''))
            is_veg = entry.get('Is_Veg', entry.get('is_veg', ''))
            annual_salary = entry.get('Annual_Salary', entry.get('annual_salary', ''))
            occupation = entry.get('Occupation', entry.get('occupation', ''))
            gunas = entry.get('Gunas', entry.get('gunas', 0))
            photo_url = entry.get('Photo_URL', entry.get('photo_url', ''))

            # Extract income tier number
            income_match = re.search(r'₹?\s*(\d+)\s*Lakh', str(annual_salary))
            income = int(income_match.group(1)) if income_match else 15

            # Extract height number
            height_match = re.search(r'(\d+)[\'\"]', str(height))
            height_ft = int(height_match.group(1)) if height_match else 6

            # Extract city
            city = entry.get('City', entry.get('city', ''))
            if not city and location:
                city = location.split(',')[0] if ',' in location else location

            profile = {
                'id': profile_id,
                'name': name,
                'age': int(age) if age and age.isdigit() else 28,
                'location': location,
                'city': city,
                'height': f"{height_ft}'0\"",
                'income': income,
                'community': caste or 'Hindu',
                'gunas': float(gunas) if gunas else 18,
                'nakshatra': 'Krittika',  # default; would need astro calc
                'rashi': 'Vrishabh',       # default; would need astro calc
                'profession': occupation || 'Data Professional',
                'whatsapp': f"91{re.search(r'(\d{10})', str(entry.get('profile_id', '') or '')).group(1) if re.search(r'(\d{10}', str(entry.get('profile_id', '') or '')) else '8886551138'}',
                'img': photo_url or f"https://via.placeholder.com/150/6366f1/ffffff?text={name.charAt(0)}",
                'about_me': about_me
            }

            profiles.append(profile)
            profiles_count += 1

        except Exception as e:
            print(f"Error extracting entry: {e}")
            continue

    return profiles


def generate_sample_profiles(count=20):
    """Generate sample profiles following the existing patterns."""
    communities = ['Hindu Telugu Goud', 'Hindu Brahmin', 'Hindu Iyer', 'Hindu Gujarati',
                   'Hindu Punjabi', 'Hindu Bengali', 'Hindu Marwari', 'Hindu South Indian']

    professions = ['Senior Data Engineer', 'Software Engineer', 'Product Manager',
                   'Data Analyst', 'Cloud Architect', 'UI/UX Designer', 'Product Lead',
                   'Engineering Manager', 'Tech Lead', 'Senior Analyst']

    locations = ['Hyderabad', 'Bangalore', 'Chennai', 'Delhi', 'Mumbai', 'Pune',
                 'Secunderabad', 'Vijayawada', 'Visakhapatnam', 'Warangal']

    profiles = []
    for i in range(count):
        profile = {
            'id': f'SHj{i+10000}',
            'name': f'Profile {i+1}',
            'age': 25 + (i % 10),  # 25-34
            'location': locations[i % len(locations)],
            'city': locations[i % len(locations)],
            'height': f"{6 + (i % 4)}'0\"",  # 6-9 ft
            'income': 15 + (i % 20),  # 15-34 L
            'community': communities[i % len(communities)],
            'gunas': 15 + (i % 18),  # 15-33
            'nakshatra': ['Krittika', 'Mrigashira', 'Rohini', 'Mirgashira', 'UttaraPhalguni'][i % 5],
            'rashi': ['Vrishabh', 'Mithuna', 'Simha', 'Kanya', 'Tula'][i % 5],
            'profession': professions[i % len(professions)],
            'whatsapp': f'91888655{100 + i:04d}',
            'img': f'https://via.placeholder.com/150/{(["6366f1","f472b6","a855f7","f97316","22c55e","ec4899"][i % 6])}/ffffff?text={chr(65+i)}',
            'about_me': f'Hello! I am a {25 + (i % 10)} year old professional working as a {professions[i % len(professions)].lower()} based out of {locations[i % len(locations)]}. I enjoy staying updated on investments, spending time outdoors, and exploring good vegetarian food spots.'
        }
        profiles.append(profile)

    return profiles


def main():
    data_dir = Path('/home/upc/pradeep-workspace/src/apps/shaadi-matchmaker/data')

    # Try to load from existing data sources
    profiles = []

    # Try lakehouse data
    lakehouse_path = Path('/home/upc/pradeep-workspace/lakehouse/silver/silver_shaadi_profiles.parquet')
    if lakehouse_path.exists():
        try:
            # Parquet requires pyarrow; fall back to JSON if not available
            import pyarrow.parquet as pq
            table = pq.read_table(str(lakehouse_path))
            df = table.to_pandas()
            # Convert to profile dicts
            for _, row in df.iterrows():
                gunas = float(row.get('Gunas', row.get('guna', row.get('gunas_score', 18))))
                profiles.append({
                    'id': str(row.get('Profile_ID', row.get('profile_id', f'SH-{i}'))),
                    'name': str(row.get('Name', row.get('name', row.get('Username', 'Unknown')))),
                    'age': int(row.get('Age', row.get('age', 28))),
                    'location': str(row.get('Location', row.get('location', 'Hyderabad'))),
                    'city': str(row.get('City', row.get('city', ''))),
                    'height': str(row.get('Height', row.get('height', '6\'0\"'))),
                    'income': _extract_income_from_salary(str(row.get('Annual_Salary', row.get('annual_salary', '₹20 Lakh to 30 Lakh')))),
                    'community': str(row.get('Caste', row.get('caste', 'Hindu'))),
                    'gunas': gunas,
                    'nakshatra': 'Krittika',
                    'rashi': 'Vrishabh',
                    'profession': str(row.get('Occupation', row.get('profession', 'Data Professional'))),
                    'whatsapp': f"91{str(row.get('profile_id', '')[-10:] if len(str(row.get('profile_id', ''))) >= 10 else '8886551138')}",
                    'img': str(row.get('Photo_URL', row.get('photo_url', f'https://via.placeholder.com/150/6366f1/ffffff?text=A'))),
                    'about_me': str(row.get('About_Me', row.get('about_me', '')))
                })
        except ImportError:
            print("pyarrow not available, trying JSON fallback...")
            # Try JSON data
            json_path = Path('/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/goud_matrimony_master.json')
            if json_path.exists():
                profiles = extract_profiles_from_json(json_path, limit=30)
        except Exception as e:
            print(f"Error loading parquet: {e}, using generated data")

    # If no profiles loaded, generate sample data
    if not profiles:
        print("Generating sample profiles...")
        profiles = generate_sample_profiles(count=30)

    # Write profiles to data file
    output_path = data_dir / 'profiles.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(profiles, f, indent=2, ensure_ascii=False)

    print(f"✅ Loaded {len(profiles)} profiles to {output_path}")

    # Also write a summary
    summary_path = data_dir / 'profiles_summary.json'
    summary = {
        'total_profiles': len(profiles),
        'age_range': f"{min(p['age'] for p in profiles)}-{max(p['age'] for p in profiles)}",
        'income_range': f"₹{min(p['income'] for p in profiles)}L - ₹{max(p['income'] for p in profiles)}L",
        'gunas_range': f"{min(p['gunas'] for p in profiles)}-{max(p['gunas'] for p in profiles)}/33",
        'communities': list(set(p['community'] for p in profiles)),
        'locations': list(set(p['location'] for p in profiles))
    }
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"📋 Summary written to {summary_path}")


def _extract_income_from_salary(salary_str):
    """Extract income L value from salary string."""
    import re
    match = re.search(r'₹?\s*(\d+)\s*Lakh', str(salary_str))
    if match:
        return int(match.group(1))
    # Try other patterns
    match = re.search(r'(\d+)\s*L', str(salary_str))
    if match:
        return int(match.group(1))
    return 15


if __name__ == '__main__':
    main()