import sys
import os

# Add backend directory to sys path to allow imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from app.services.lesson_service import LessonService

def run_test():
    print("Testing LessonService Initialization...")
    service = LessonService()
    
    print("\nTest 1: Normal Retrieval (Photosynthesis, tamil, easy)")
    content = service.get_lesson("Photosynthesis", "tamil", "easy")
    print(f"Result: {content}")
    assert "தாவரங்கள் சூரிய ஒளியை பயன்படுத்தி தங்கள் உணவை உருவாக்குகின்றன" in content or "தாவரங்கள் சூரிய ஒளியை" in content
    
    print("\nTest 2: Missing Language Fallback (Cell Division, gibberish, standard)")
    content2 = service.get_lesson("Cell Division", "gibberish", "standard")
    print(f"Result: {content2}")
    assert "Cell division is the biological process" in content2
    
    print("\nTest 3: Missing Level Fallback (Ecosystem, hindi, gibberish)")
    content3 = service.get_lesson("Ecosystem", "hindi", "gibberish")
    print(f"Result: {content3}")
    assert "एक पारिस्थितिकी तंत्र अपने पर्यावरण के साथ बातचीत करने वाले जीवित जीवों का एक समुदाय है" in content3
    
    print("\nTest 4: Missing Topic")
    content4 = service.get_lesson("Quantum Physics")
    print(f"Result: {content4}")
    assert "not found" in content4.lower()

    print("\nALL TESTS PASSED!")

if __name__ == "__main__":
    run_test()
