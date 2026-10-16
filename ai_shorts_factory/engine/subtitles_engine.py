"""
Dynamic Subtitle Engine
Generates Hormozi/MrBeast-style animated ASS subtitles with word-by-word karaoke highlights.
"""
from pathlib import Path
from ..config import SUBTITLE_STYLE, VIDEO_WIDTH, VIDEO_HEIGHT

class SubtitleEngine:
    def __init__(self, style_config=None):
        self.style = style_config or SUBTITLE_STYLE

    def format_time_ass(self, seconds):
        """Formats seconds into ASS timestamp: H:MM:SS.cc"""
        hrs = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        centisecs = int(round((seconds - int(seconds)) * 100))
        if centisecs >= 100:
            centisecs = 99
        return f"{hrs}:{mins:02d}:{secs:02d}.{centisecs:02d}"

    def generate_ass_subtitles(self, sentence_boundaries, output_ass_path):
        """
        Takes sentence boundaries and creates dynamic animated ASS subtitles.
        """
        output_ass_path = Path(output_ass_path)
        output_ass_path.parent.mkdir(parents=True, exist_ok=True)

        header = f"""[Script Info]
Title: AI Shorts Auto Subtitles
ScriptType: v4.00+
PlayResX: {VIDEO_WIDTH}
PlayResY: {VIDEO_HEIGHT}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{self.style["font_name"]},{self.style["font_size"]},{self.style["primary_color"]},&H000000FF,{self.style["outline_color"]},{self.style["back_color"]},-1,0,0,0,100,100,2,0,1,{self.style["outline_width"]},{self.style["shadow_depth"]},2,60,60,{self.style["margin_v"]},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        dialogue_lines = []
        words_per_card = self.style.get("words_per_card", 3)
        highlight_color = self.style["highlight_color"]
        primary_color = self.style["primary_color"]

        for sentence in sentence_boundaries:
            raw_text = sentence["text"].strip().upper()
            start_time = sentence["start"]
            duration = sentence["duration"]
            words = raw_text.split()
            if not words:
                continue

            # Break sentence into cards of 2-3 words
            cards = [words[i:i + words_per_card] for i in range(0, len(words), words_per_card)]
            
            # Distribute sentence duration across cards based on word count
            total_words = len(words)
            card_start = start_time

            for card in cards:
                card_word_count = len(card)
                card_duration = duration * (card_word_count / total_words)
                card_end = card_start + card_duration

                # Within this card, highlight each word sequentially
                word_duration = card_duration / card_word_count
                for word_idx, active_word in enumerate(card):
                    w_start = card_start + (word_idx * word_duration)
                    w_end = w_start + word_duration

                    # Build text with active word highlighted
                    formatted_words = []
                    for idx, w in enumerate(card):
                        if idx == word_idx:
                            formatted_words.append("{\\c" + highlight_color + "&}" + w + "{\\c" + primary_color + "&}")
                        else:
                            formatted_words.append(w)

                    line_text = " ".join(formatted_words)
                    start_str = self.format_time_ass(w_start)
                    end_str = self.format_time_ass(w_end)

                    dialogue_lines.append(
                        f"Dialogue: 0,{start_str},{end_str},Default,,0,0,0,,{line_text}"
                    )

                card_start = card_end

        ass_content = header + "\n".join(dialogue_lines) + "\n"
        output_ass_path.write_text(ass_content, encoding="utf-8")
        return str(output_ass_path)
