import json
import os
import logging

logger = logging.getLogger("LessonService")

class LessonService:
    def __init__(self):
        self.lessons = {}
        self._load_lessons()

    def _load_lessons(self):
        try:
            file_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'demo_lessons_multilingual.json')
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for lesson in data:
                    topic = lesson.get('topic')
                    if topic:
                        self.lessons[topic] = lesson
            logger.info(f"DEMO LOG: Loaded {len(self.lessons)} multilingual lessons into memory.")
        except Exception as e:
            logger.error(f"DEMO LOG ERROR: Failed to load demo lessons: {e}")

    def get_lesson(self, topic, language='english', level='standard'):
        """
        Retrieves a hardcoded lesson string based on topic, language, and level.
        Enforces strict fallbacks and generates content if not found in dataset.
        """
        # Normalize inputs
        language = language.lower().strip()
        level_input = level.lower().strip()

        # Map frontend levels to internal keys
        if 'easy' in level_input or 'begin' in level_input: 
            level_key = 'level_easy'
        elif 'expert' in level_input or 'detail' in level_input or 'adv' in level_input: 
            level_key = 'level_expert'
        else: 
            level_key = 'level_standard'

        lesson = self.lessons.get(topic)
        
        if not lesson:
            logger.info(f"DEMO LOG: Topic '{topic}' not in dataset. Generating content...")
            return self._generate_lesson(topic, level_key, language)

        # Fetch translations
        translations = lesson.get('translations', {})
        
        # Fallback to English if language not found
        lang_data = translations.get(language)
        if not lang_data:
            logger.warning(f"DEMO LOG: Language '{language}' not found for topic '{topic}'. Falling back to English.")
            lang_data = translations.get('english', {})
            language = 'english'

        # Fetch level-specific content
        content = lang_data.get(level_key)
        
        # Fallback to standard if level not found in dataset
        if not content:
            logger.warning(f"DEMO LOG: Level '{level_key}' not found for language '{language}'. Falling back to standard.")
            content = lang_data.get('level_standard')
            if not content:
                return self._generate_lesson(topic, level_key, language)

        return content

    def _generate_lesson(self, topic, level_key, language):
        """
        Generates lesson content based on the level requirements if topic is not in dataset.
        """
        prefix = f"Regarding {topic}: " if language == 'english' else f"विषय {topic} के बारे में: "
        
        if level_key == 'level_easy':
            # 1–2 short sentences, simple words
            return f"{topic} is very important. It helps us learn about science and nature in a simple way."
        
        elif level_key == 'level_expert':
            # Detailed explanation, technical terms
            return (f"The theoretical framework of {topic} encompasses various advanced scientific parameters. "
                    f"It involves complex interactions within ecological or physical systems, often requiring "
                    f"multi-disciplinary analysis and high-level empirical validation to fully comprehend its "
                    f"functional mechanics and systemic implications.")
        
        else: # level_standard
            # Medium explanation, clear concepts
            return (f"{topic} is a significant concept in the scientific community. It explains how different "
                    f"factors work together to produce observable results in our environment. Understanding "
                    f"{topic} helps students build a solid foundation in core scientific principles.")
