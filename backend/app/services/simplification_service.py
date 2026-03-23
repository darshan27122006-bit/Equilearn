import logging
import re

# Configure logging
logger = logging.getLogger("SimplificationService")

class SimplificationService:
    def __init__(self):
        self._cache = {}

    def simplify_text(self, text, level='medium', style='standard'):
        """
        Simplifies text based on level with logging and demo-ready heuristics.
        Levels: easy, detailed
        """
        if not text:
            return ""

        # Normalize level names for demo consistency
        level = level.lower().strip()
        if 'easy' in level or 'begin' in level: level = 'easy'
        elif 'expert' in level or 'detail' in level or 'adv' in level: level = 'expert'
        else: level = 'standard'

        import hashlib
        cache_key = hashlib.md5(f"{text}_{level}_{style}_v2".encode('utf-8')).hexdigest()
        if cache_key in self._cache:
            logger.info(f"DEMO LOG: Cache HIT for simplification (Level: {level})")
            return self._cache[cache_key]

        logger.info(f"DEMO LOG: Simplification Request -> Level: {level} | Style: {style}")
        logger.info(f"DEMO LOG: Input Lesson Text Snippet: {text[:100]}...")

        try:
            sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
            
            if not sentences:
                return text

            if level == 'easy':
                simplified = self._generate_easy(sentences)
            elif level == 'expert':
                simplified = self._generate_expert(text)
            else:
                simplified = self._generate_standard(sentences)
                
            # Add Readability Comparison metrics directly to the output or as a wrapper, 
            # but usually this returns standard text. We will return just the text here to not break the API,
            # but the validation_service handles the validation logic in the endpoint.
                
            self._cache[cache_key] = simplified
            return simplified

        except Exception as e:
            logger.error(f"DEMO LOG ERROR: Simplification failed: {e}")
            return text

    def _generate_easy(self, sentences):
        # 1. Shorten sentences (keep first half roughly)
        # 2. Limit output length (max 3 sentences)
        
        easy_sentences = []
        for s in sentences[:3]:
            # Replace complex words (basic heuristic)
            s = s.replace("biochemical", "life")
            s = s.replace("process", "way")
            s = s.replace("interacting", "working")
            s = s.replace("environment", "home")
            s = s.replace("fundamental", "basic")
            s = s.replace("mechanism", "system")
            
            # Shorten if too long
            words = s.split()
            if len(words) > 12:
                s = " ".join(words[:12]) + "..."
            easy_sentences.append(s.capitalize() + ".")
            
        return " ".join(easy_sentences)

    def _generate_standard(self, sentences):
        # Moderate simplification - keep structure but cap length
        standard_sentences = []
        for s in sentences[:5]:
            words = s.split()
            if len(words) > 20:
                 s = " ".join(words[:20]) + "..."
            standard_sentences.append(s.capitalize() + ".")
        return " ".join(standard_sentences)

    def _generate_expert(self, text):
        # Return near-original with minor clarity formatting
        return f"{text}\n\n*Note: This is the expert-level advanced material.*"
