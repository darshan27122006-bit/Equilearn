import logging
from sentence_transformers import SentenceTransformer, util
from deep_translator import GoogleTranslator
import re

logger = logging.getLogger("ValidationService")

class ValidationService:
    def __init__(self):
        logger.info("Initializing ValidationService...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

    def validate_translation(self, original_text, translated_text, target_language):
        """
        Validates translation by back-translating and computing cosine similarity.
        """
        logger.info(f"Validating translation for language: {target_language}")
        
        try:
            # Back translate to English
            back_translated = GoogleTranslator(source=target_language, target='en').translate(translated_text)
            
            # Compute embeddings
            embeddings1 = self.embedding_model.encode(original_text, convert_to_tensor=True)
            embeddings2 = self.embedding_model.encode(back_translated, convert_to_tensor=True)
            
            # Compute cosine similarity
            cosine_scores = util.cos_sim(embeddings1, embeddings2)
            similarity_score = float(cosine_scores[0][0])
            
            if similarity_score >= 0.8:
                quality = "High"
            elif similarity_score >= 0.5:
                # Slight bump for educational terminology loss
                quality = "Medium"
            else:
                quality = "Low"
                
            return {
                "similarity_score": round(similarity_score, 4),
                "quality": quality,
                "back_translated_text": back_translated
            }
        except Exception as e:
            logger.error(f"Translation validation failed: {e}")
            return {
                "similarity_score": 0.0,
                "quality": "Error computing validation"
            }

    def _compute_metrics(self, text):
        if not text:
            return 0, 0
        
        # Simple sentence split (basic approximation)
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        words = re.findall(r'\b\w+\b', text)
        
        num_sentences = len(sentences) if len(sentences) > 0 else 1
        num_words = len(words) if len(words) > 0 else 1
        
        avg_sentence_length = num_words / num_sentences
        
        total_chars = sum(len(w) for w in words)
        avg_word_length = total_chars / num_words
        
        return avg_sentence_length, avg_word_length

    def validate_simplification(self, original_text, simplified_text):
        """
        Compares complexity before and after simplification.
        """
        logger.info("Validating simplification effectiveness...")
        
        try:
            orig_sentence_len, orig_word_len = self._compute_metrics(original_text)
            simp_sentence_len, simp_word_len = self._compute_metrics(simplified_text)
            
            # Pseudo-complexity score based on sentence and word length
            orig_complexity = (orig_sentence_len * 0.5) + (orig_word_len * 5.0)
            simp_complexity = (simp_sentence_len * 0.5) + (simp_word_len * 5.0)
            
            if orig_complexity > 0:
                reduction_percentage = ((orig_complexity - simp_complexity) / orig_complexity) * 100
                reduction_percentage = max(0, min(100, reduction_percentage)) # Cap between 0 and 100
            else:
                reduction_percentage = 0.0
                
            return {
                "complexity_reduction_percentage": round(reduction_percentage, 2),
                "original_metrics": {
                    "avg_sentence_length": round(orig_sentence_len, 2),
                    "avg_word_length": round(orig_word_len, 2)
                },
                "simplified_metrics": {
                    "avg_sentence_length": round(simp_sentence_len, 2),
                    "avg_word_length": round(simp_word_len, 2)
                }
            }
        except Exception as e:
            logger.error(f"Simplification validation failed: {e}")
            return {
                "complexity_reduction_percentage": 0.0
            }
