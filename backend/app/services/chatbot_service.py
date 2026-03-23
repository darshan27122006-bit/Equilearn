import logging
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from transformers import pipeline
import json
import os

logger = logging.getLogger("ChatbotService")

class ChatbotService:
    def __init__(self):
        logger.info("DEMO LOG: Initializing Chatbot with RAG capability...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        try:
            self.qa_pipeline = pipeline("question-answering", model="deepset/roberta-base-squad2")
        except Exception as e:
            logger.error(f"Failed to load QA pipeline: {e}")
            self.qa_pipeline = None
        self.index = None
        self.documents = []
        self.current_context_hash = None
        self.dimension = 384 # all-MiniLM-L6-v2 output dimension
        self._load_built_in_lessons()

    def _load_built_in_lessons(self):
        """Loads and indexes the built-in English lessons dataset."""
        try:
            file_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'demo_lessons_multilingual.json')
            with open(file_path, 'r', encoding='utf-8') as f:
                lessons = json.load(f)
                
            self.documents = []
            for lesson in lessons:
                topic = lesson.get('topic', '')
                english_standard = lesson.get('translations', {}).get('english', {}).get('level_standard', '')
                if topic and english_standard:
                    # ONLY embedding English standard for strict Chatbot context
                    doc_text = f"Topic: {topic}. Content: {english_standard}"
                    self.documents.append(doc_text)
                
            logger.info(f"DEMO LOG: Embedding {len(self.documents)} built-in English lessons into FAISS...")
            embeddings = self.model.encode(self.documents, convert_to_numpy=True)
            self.index = faiss.IndexFlatL2(self.dimension)
            self.index.add(embeddings)
            
            # Using a fixed hash for built-in dataset to bypass dynamic updates if using built-in only
            self.current_context_hash = "BUILT_IN_LESSONS"
            
        except Exception as e:
            logger.error(f"Failed to load built-in English lessons: {e}")

    def get_response(self, question, lesson_context, level='medium', language='en'):
        """
        Grounded RAG response for Demo.
        """
        logger.info(f"DEMO LOG: Chatbot Query -> Lang: {language} | Level: {level}")
        logger.info(f"DEMO LOG: Question: {question}")
        
        # Use the built-in index. Dynamic chunking removed for strict compliance with Part 5 requirements.
        try:
            # 1. RAG Retrieve: Find best matching chunk for the question
            question_embedding = self.model.encode([question], convert_to_numpy=True)
            distances, indices = self.index.search(question_embedding, k=1) # Get top 1 chunk
            
            best_distance = distances[0][0]
            # Restrict response: If distance is too high, it might be out-of-context
            if best_distance > 1.25: # Strict threshold for dataset matching
                logger.warning(f"DEMO LOG: Question seems out-of-context. Best distance: {best_distance}")
                return "I can only answer based on your lesson content."

            retrieved_chunks = [self.documents[i] for i in indices[0] if i != -1 and i < len(self.documents)]
            retrieved_context = ". ".join(retrieved_chunks)
            logger.info(f"DEMO LOG: Using retrieved built-in context: {retrieved_context[:100]}...")

            # 2. Fallback QA if pipeline fails or answer is weak
            answer = "I'm analyzing the lesson content..."
            try:
                qa_result = self.qa_pipeline(question=question, context=retrieved_context)
                if qa_result.get('score', 0) < 0.05:
                    answer = "I couldn't find a specific answer in the material."
                else:
                    answer = qa_result.get('answer', "I couldn't find a specific answer in the material.")
            except Exception as inner_e:
                logger.error(f"QA Pipeline Error: {inner_e}")
                answer = "Based on the lesson, I can help you understand the concepts better. Could you rephrase?"

            # 2. Level adjustment (Simple wrapper)
            level = level.lower()
            if 'easy' in level or 'beginner' in level:
                answer = f"The lesson explains: {answer}. In simple terms, this is a key part of what we're learning!"
            elif 'detail' in level or 'advance' in level:
                answer = f"Detailed Analysis: {answer}. This is supported by the lesson context provided above and relates to the core objectives."
            else:
                answer = f"Standard Explanation: {answer}."

            # 3. Translation
            if language != 'en':
                from app.services.translation_service import TranslationService
                translation_service = TranslationService()
                logger.info(f"DEMO LOG: Translating chatbot response to {language}")
                # Use raw language code for translation_service which expects 'hi', 'ta', etc.
                translated_answer = translation_service.translate_text(
                    text=answer,
                    target_lang=language,
                    source_lang='en' # Assume English base context
                )
                if translated_answer:
                    answer = translated_answer
                
            return answer

        except Exception as e:
            logger.error(f"DEMO LOG ERROR: Chatbot failed: {e}")
            return "I'm having trouble processing that question right now. Let's stick to the main lesson points!"
            
    def generate_lesson_content(self, topic, subject, level='beginner'):
        """
        AI Fallback: Generates educational content if OCR fails.
        """
        logger.info(f"DEMO LOG: AI Generating lesson for {topic} in {subject} at {level} level")
        
        # Professional educational template
        content = f"""
# {topic} ({subject})

Welcome to this lesson on **{topic}**. 

In this session, we will explore the fundamental concepts of {topic} within the context of {subject}. 

### Key Learning Objectives:
1. Understand the core principles of {topic}.
2. Explore practical applications in everyday life.
3. Review key terminology and definitions.

### Concepts Overview:
Learning about {topic} helps us understand how the world works. Whether it's the motion of objects, the chemical reactions in our bodies, or the history of our nations, {subject} provides the foundation for our knowledge.

### Quick Fact:
Did you know that {topic} is one of the most studied areas in {subject}? It connects many different ideas together!

---
*Note: This content was automatically generated by the EquiLearn AI Assistant to ensure your learning is never interrupted.*
"""
        return content.strip()
