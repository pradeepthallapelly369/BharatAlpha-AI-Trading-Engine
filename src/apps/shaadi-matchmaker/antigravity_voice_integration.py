#!/usr/bin/env python3
"""
Antigravity Voice Integration for Shaadi Matchmaker

This script integrates the Shaadi Matchmaker app with the Antigravity Voice Agent system,
allowing voice-controlled operation of the matchmaking app via the Antigravity Voice framework.

Features:
- Voice-controlled profile search and filtering
- 33 Guna compatibility matching via voice
- WhatsApp chat initiation by voice
- Status reporting and app controls
- Works with Antigravity Voice Agent (Universal Gateway Edition)
"""

import json
import os
import sys
from pathlib import Path

# Add the antigravity voice agent tools to path
sys.path.insert(0, '/home/upc/pradeep-workspace/src/apps/antigravity-voice-agent')

try:
    from tools import (
        execute_command,
        read_file,
        write_file,
        list_directory,
        search_code,
        get_workspace_summary,
        set_workspace
    )
    TOOLS_AVAILABLE = True
except ImportError:
    TOOLS_AVAILABLE = False


def load_profiles():
    """Load profiles from the matchmaker data file."""
    data_path = Path('/home/upc/pradeep-workspace/src/apps/shaadi-matchmaker/data/profiles.json')
    if data_path.exists():
        with open(data_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []


def get_matchmaker_status():
    """Get current matchmaker app status."""
    profiles = load_profiles()
    return {
        'total_profiles': len(profiles),
        'app': 'Shaadi Matchmaker',
        'guna_system': '33 Guna Vedic Compatibility',
        'voice_enabled': True
    }


def search_profiles_by_guna(min_gunas: int, max_income: int = None, community: str = None):
    """Search profiles by guna compatibility and other filters."""
    profiles = load_profiles()

    filtered = []
    for profile in profiles:
        # Check minimum gunas
        if profile.get('gunas', 0) < min_gunas:
            continue

        # Check income filter
        if max_income and profile.get('income', 0) < max_income:
            continue

        # Check community filter
        if community and profile.get('community', '').lower() != community.lower():
            continue

        filtered.append(profile)

    # Sort by gunas (highest first)
    filtered.sort(key=lambda p: p.get('gunas', 0), reverse=True)
    return filtered


def render_profile_for_voice(profile):
    """Render a profile in a voice-friendly format."""
    return f"""
    Profile: {profile.get('name', 'Unknown')}
    Age: {profile.get('age', 'Unknown')}
    Location: {profile.get('location', 'Unknown')}
    Community: {profile.get('community', 'Unknown')}
    Guna Match: {profile.get('gunas', 0)}/33 Gunas
    Income: ₹{profile.get('income', 0)}L per annum
    Profession: {profile.get('profession', 'Not specified')}
    WhatsApp: {profile.get('whatsapp', 'Not available')}
    """


def initiate_whatsapp_chat(whatsapp_number: str):
    """Initiate a WhatsApp chat with a match."""
    # Open WhatsApp web
    command = f"xdg-open https://wa.me/{whatsapp_number} 2>/dev/null || open https://wa.me/{whatsapp_number}"
    try:
        execute_command(command)
        return f"Opening WhatsApp chat with {whatsapp_number}..."
    except Exception as e:
        return f"Could not open WhatsApp: {str(e)}"


def handle_voice_command(command: str) -> str:
    """Handle voice commands for the Shaadi Matchmaker."""
    lower = command.lower().strip()

    # Status check
    if any(word in lower for word in ['status', 'how', 'running', 'state']):
        status = get_matchmaker_status()
        return f"{status['app']} is active. {status['total_profiles']} profiles loaded. {status['guna_system']} system ready for voice commands."

    # Search by minimum gunas
    import re
    gunas_match = re.search(r'(\d+)\s*guna|gunas?\s*(\d+)|minimum\s*(\d+)|above\s*(\d+)|minimum\s*(\d+)\s*guna', lower)
    if gunas_match:
        # Extract the number from any capturing group
        min_gunas = None
        for i in range(1, 6):
            if gunas_match.group(i):
                min_gunas = int(gunas_match.group(i))
                break

        if min_gunas:
            results = search_profiles_by_guna(min_gunas)
            if results:
                response = f"Found {len(results)} matches with {min_gunas}+ gunas:\n"
                for profile in results[:3]:  # Top 3 for voice
                    response += render_profile_for_voice(profile) + "\n"
                response += "Would you like to chat via WhatsApp with any of these matches?"
                return response
            else:
                return f"No matches found with {min_gunas}+ gunas. Would you like to lower the threshold?"

    # WhatsApp chat initiation
    if 'whatsapp' in lower or 'chat' in lower or 'message' in lower:
        # Try to find a profile number or reference
        num_match = re.search(r'(\d+)\s*whatsapp|whatsapp\s*(\d+)|chat\s*with\s*(\d+)|profile\s*(\d+)', lower)
        if num_match:
            profile_num = None
            for i in range(1, 5):
                if num_match.group(i):
                    profile_num = int(num_match.group(i))
                    break

            if profile_num:
                profiles = load_profiles()
                if profile_num <= len(profiles):
                    profile = profiles[profile_num - 1]
                    return initiate_whatsapp_chat(profile.get('whatsapp', ''))
                else:
                    return f"Profile {profile_num} not found. Available profiles: 1-{len(profiles)}"

    # List all profiles
    if any(word in lower for word in ['list', 'show', 'all profiles', 'profiles']):
        profiles = load_profiles()
        if profiles:
            response = f"Total: {len(profiles)} profiles loaded.\n"
            for i, profile in enumerate(profiles[:5], 1):
                response += f"{i}. {profile.get('name', 'Unknown')} - {profile.get('gunas', 0)}/33 gunas - {profile.get('community', 'Unknown')}\n"
            if len(profiles) > 5:
                response += f"...and {len(profiles) - 5} more profiles."
            return response
        return "No profiles loaded."

    # Help command
    if any(word in lower for word in ['help', 'what can you do', 'commands']):
        return """
        Shaadi Matchmaker Voice Commands:
        - "Status" - Check app status
        - "Find matches with X+ gunas" - Search by compatibility
        - "Show all profiles" - List all profiles
        - "Chat with profile X" - WhatsApp chat with profile number
        - "Help" - Show this help message
        """

    return "I didn't understand that command. Say 'help' for available commands."


def main():
    """Main entry point for Antigravity Voice Matchmaker integration."""
    print("=" * 60)
    print("Antigravity Voice - Shaadi Matchmaker Integration")
    print("=" * 60)
    print()

    # Initialize and check status
    status = get_matchmaker_status()
    print(f"App: {status['app']}")
    print(f"Profiles: {status['total_profiles']}")
    print(f"Guna System: {status['guna_system']}")
    print()

    # Load profiles
    profiles = load_profiles()
    print(f"Loaded {len(profiles)} profiles from data/profiles.json")
    print()

    print("Voice commands available:")
    print("  - 'status' - Check app status")
    print("  - 'find matches with X+ gunas' - Search by compatibility")
    print("  - 'show all profiles' - List all profiles")
    print("  - 'chat with profile X' - WhatsApp chat with profile")
    print("  - 'help' - Show available commands")
    print("  - 'exit' - Quit the integration")
    print()

    # Simple command loop for demonstration
    while True:
        try:
            command = input("\nAntigravity Voice> ").strip()

            if command.lower() in ('exit', 'quit', 'goodbye', 'stop'):
                print("Goodbye! Shaadi Matchmaker voice integration shutting down.")
                break

            if command.lower() == 'help':
                print(handle_voice_command('help'))
                continue

            if command.lower() == 'status':
                print(handle_voice_command('status'))
                continue

            result = handle_voice_command(command)
            print(f"\n{result}")

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()