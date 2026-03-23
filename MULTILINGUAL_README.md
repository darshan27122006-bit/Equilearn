# EquiLearn: Multilingual System Architecture & Implementation

## Overview
The EquiLearn application is designed to empower education through technological and linguistic diversity. A core feature of the platform is its AI-driven multilingual learning assistant, which supports over 15 local and minority languages (e.g., Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati, Kannada, Malayalam, Odia, etc.) alongside major global languages like English.

This document outlines how the multilingual system was generated and implemented across the stack, ensuring that both the user interface and the core educational content are fully accessible to cross-linguistic users.

---

## 1. UI Localization (Static Content)
The user interface strings (buttons, headers, navigation, generic messages) are fully localized using a lightweight, statically-typed dictionary approach.

- **File Location:** `src/app/utils/translations.ts`
- **Implementation Strategy:**
  - A comprehensive JavaScript object (`UI_TRANSLATIONS`) maps language codes (e.g., `en`, `hi`, `ta`) to key-value pairs of translated strings.
  - A utility function `t(key: string, lang: Language)` is exported and utilized throughout the React application.
  - **Resilience:** The `t()` function includes a built-in fallback mechanism. If a specific translation key is missing in the target language, it gracefully falls back to the English equivalent (`en`), or returns the raw key if no English version exists.

## 2. Dynamic Content Translation (Educational Lessons)
Educational content (like AI-generated or pre-authored lessons) requires a more dynamic approach beyond UI strings. We implemented a backend-driven service to deliver multilingual content tailored to language and complexity level.

- **File Location:** `backend/app/services/lesson_service.py`
- **Data Source:** Pre-translated lesson structures are maintained in `data/demo_lessons_multilingual.json`.
- **Implementation Details:**
  - The Python `LessonService` loads the JSON syllabus into memory during application initialization.
  - The `get_lesson(topic, language, level)` method processes frontend requests.
  - **Robust Fallback Strategy:** To prevent user interruption, the service features strict internal fallbacks:
    1. **Language Fallback:** If a lesson for a topic is requested in a language that hasn't been translated yet, the backend spots the missing dictionary key and automatically supplies the English translation while logging a system warning.
    2. **Complexity Level Fallback:** If the user requests an 'expert' difficulty that isn't available in their selected language, the system seamlessly defaults down to the 'standard' level rather than failing.

## 3. UI State Management & Re-rendering
To ensure the application feels native and responsive to the user's language choices, global state management handles the current language selection.

- **File Location:** `src/app/components/StudentDashboard.tsx` (and surrounding context)
- **Implementation Details:**
  - A `selectedLanguage` state hook is maintained at the root levels of dashboards or globally via React Context.
  - This state is bound to a dropdown language selector. Emitting a change immediately updates the `selectedLanguage` across all child components.
  - React triggers a full re-render, instantaneously refreshing all static UI boundaries via the `t()` function, and subsequently firing off asynchronous hooks to the backend API (`/api/lesson`) to refetch the lesson text in the new language or desired complexity level.

## 4. AI & Speech Integrations
Accessibility isn't just visual text; learning is massively enhanced by auditory and responsive AI tools tailored to the user's language.

- **File Location:** `src/app/utils/ai-services.ts`
- **Implementation Details:**
  - **Text-to-Speech (TTS):** The `speakText(text, language)` integration utilizes underlying browser or backend Audio API capabilities (like `gTTS`) to audibly read the lessons aloud in the currently active dialect.
  - **Speech-to-Text (STT):** Integrations with the `Web Speech API` (`startSpeechRecognition`) are configured with the specific `selectedLanguage` locale, enabling users to ask the AI questions in their native spoken tongue.
  - **On-Demand Translation:** Functions like `translateToAllLanguages` and external API bridging hooks map dynamic, real-time queries (such as "Ask AI a Doubt") to underlying neural NLP models natively aware of the chosen language.

---

## Future Roadmap & Scaling
- **Automated AI Fallbacks:** Overriding the static backend fallback (English) with real-time translation calls to an LLM provider if a given language/topic pairing isn't pre-cached in our DB.
- **Enhanced Regional Dialects:** Adding more nuanced language mappings within the `translations.ts` matrix to distinguish regional language boundaries.
- **Crowdsourced Adjustments:** A feature in the teacher portal where generated translations can be manually tweaked and saved back into the content repository.
