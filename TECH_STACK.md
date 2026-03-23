# 🛠️ Equilearn Technology Stack

Equilearn is a cutting-edge, AI-powered multilingual learning assistant designed to bridge linguistic gaps in education. This document details the technology stack used to build and power the application.

---

## 💻 Frontend Architecture

The frontend is built for performance, accessibility, and a premium user experience using a modern React ecosystem.

### **Core Framework & Language**
- **React 18.3.1**: Modern library for building user-interfaces.
- **TypeScript**: Ensuring type safety and robust code development.
- **Vite 6.3.5**: Lightning-fast build tool and development server.

### **Styling & UI Components**
- **Tailwind CSS v4.0**: Utility-first CSS framework for rapid and consistent styling.
- **Radix UI**: Unstyled, accessible UI primitives for components like Dialogs, Popovers, and Tabs.
- **Shadcn UI**: Beautifully designed components built on top of Radix UI.
- **Material UI (MUI)**: Used for specific complex components and icon sets.
- **Framer Motion**: Powering smooth micro-animations and transitions.
- **Lucide React**: Comprehensive and consistent icon library.

### **State Management & Data Handling**
- **React Hooks**: Managing local and component state.
- **Context API**: Handling global application states (Authentication, Theme).
- **Recharts**: For interactive and responsive data visualizations in dashboards.

---

## ⚙️ Backend Architecture

The backend is a robust Python-based API following a modular and scalable architecture.

### **Framework & Server**
- **Flask 3.0.0**: Lightweight and flexible WSGI web application framework.
- **Waitress/Gunicorn**: Production-grade WSGI servers.
- **JWT (JSON Web Tokens)**: Secure stateless authentication system handled via `flask-jwt-extended`.

### **Databases & ORM**
- **MongoDB**: Primary NoSQL database for flexible content storage and user data (handled via `pymongo`).
- **SQLAlchemy (SQLite/PostgreSQL)**: ORM for structured data management, supporting both development and production environments.
- **faiss-cpu**: Vector database functionality for efficient semantic search and AI retrieval.

---

## 🤖 AI & Machine Learning Integration

The core intelligence of Equilearn comes from a suite of advanced AI/ML services and libraries.

### **Natural Language Processing (NLP)**
- **HuggingFace Transformers**: Powering language models for translation and text simplification.
- **indic-nlp-library**: Specialized processing for Indian regional languages.
- **Deep Translator**: Integration for multilingual translation services.
- **Langdetect**: Automatic identification of content language.

### **Speech & Audio Processing**
- **OpenAI Whisper**: High-accuracy speech-to-text (STT) for voice interactions.
- **gTTS (Google Text-to-Speech)**: Generating natural-sounding audio for learning content.
- **SpeechRecognition**: Supporting browser-based and server-side voice input.
- **MoviePy & OpenCV**: Handling video/audio extraction and visual processing.

### **OCR & Document Processing**
- **Pytesseract (Tesseract OCR)**: Extracting text from images and scanned documents.
- **pdfplumber & pdf2image**: Processing and converting PDF learning materials.
- **Python-docx**: Managing Word document content.

---

## 🛠️ Development & DevOps Tools

- **Node.js & npm**: Frontend package management and execution.
- **Python 3.x**: Powering the backend and AI services.
- **ESLint & Prettier**: Maintaining code quality and formatting consistency.
- **PostCSS**: Advanced CSS transformation.

---

## 🚀 Key Technical Features
- **Responsive Design**: Optimized for Desktop, Tablet, and Mobile.
- **Offline Capabilities**: Leveraging browser `localStorage` and caching for low-bandwidth scenarios.
- **Real-time Processing**: Fast AI-driven feedback loops for student queries.
- **Accessibility (A11y)**: Semantic HTML and ARIA standards for inclusive learning.

---

*Last Updated: March 2026*
