# AI Assignment Evaluation System - Technical Documentation

## 1. Project Overview
The AI Assignment Evaluation System is an automated grading pipeline designed to evaluate student theory submissions provided as PDF files. The system intelligently compares student answers against a standard rubric, applying partial marking, ignoring grammatical errors, and heavily punishing plagiarism. 

Instead of relying on fragile keyword-matching, the system leverages modern **Natural Language Processing (NLP)** and **Machine Learning (ML)** to understand the *semantic meaning* of a student's answer.

---

## 2. Core Machine Learning & NLP Algorithms

### A. Deep Learning Model & Semantic Grading
The system does not rely on simple keyword matching. Instead, the core grading is 100% driven by a state-of-the-art Machine Learning pipeline:

1. **Transformer-Based Neural Network (`all-MiniLM-L6-v2`)**: 
   We utilize a pre-trained **Siamese BERT-Network** from the Sentence Transformers library. Rather than reading text as raw words, this neural network has been trained on millions of sentences to understand true language context. When it processes a student's answer, it outputs a "Vector Embedding" (a dense list of 384 numbers representing the exact conceptual meaning of the sentence).
2. **Cosine Similarity Algorithm**: 
   Once the neural network converts both the "Expected Answer" and the "Student's Answer" into these numerical vectors, we use the Cosine Similarity algorithm (via the `scikit-learn` ML library) to calculate the mathematical angle between the two vectors in a high-dimensional space. 
   - If the angle is very small (the vectors point in the same direction), the algorithm proves the semantic meaning is highly accurate, even if the student used entirely different words than the rubric.
   - This perfectly achieves the project requirement: *"Focus on semantic meaning. Accept paraphrased answers if conceptually correct. Do not depend only on keyword matching."*

**Grading Thresholds (Based on Cosine Similarity):**
- **>= 0.85**: Full Marks (Excellent conceptual accuracy)
- **>= 0.70**: 75% Marks (Good, but missing precision)
- **>= 0.50**: 50% Marks (Partially correct)
- **< 0.50**: 0 Marks (Irrelevant or incorrect)

### B. Plagiarism Detection (Sequence Matching)
While the ML model handles the *meaning*, the system also includes an algorithmic check for raw copy-pasting using Python's `SequenceMatcher`. It calculates the exact string-matching ratio between the student's answer and the answer key.

**Plagiarism Business Logic:**
- **> 80% Exact Match**: Severe Plagiarism. The student receives **0 marks** for the question, and the submission is flagged for administrative review.
- **60% - 80% Exact Match**: High Plagiarism. The student receives only **25%** of the marks they earned semantically, and the submission is flagged for administrative review.
- **< 60% Exact Match**: Normal evaluation. Common technical definitions are safely ignored by the plagiarism checker, as they do not constitute an 80% exact match of the entire answer string.

---

## 3. System Workflow

1. **PDF Extraction**: The student's submitted PDF is parsed using `PyPDF2`. Regular expressions (Regex) are used to split the document block-by-block to isolate individual answers (e.g., parsing text between `Q1:` and `Q2:`).
2. **Missing Answer Detection**: The system checks the parsed answers against the 10-question `rubric.json`. If a question is entirely missing from the PDF, it is automatically assigned 0 marks and flagged as "Not Attempted".
3. **Pipeline Evaluation**: 
   - Each answer passes through the Plagiarism Checker.
   - Each answer passes through the Semantic ML Model.
   - Marks are awarded, and dynamic textual feedback is generated per question.
4. **Final Scoring**: The system aggregates the marks obtained across all 10 questions to calculate the final percentage (out of 100%).

---

## 4. File Architecture

* **`ai_evaluator.py`**: The core backend ML engine. This file contains the `AIEvaluationSystem` class and handles all AI loading, cosine similarity calculations, and grading logic. (Independent of any UI, ready for Django integration).
* **`rubric.json`**: The central database/reference file containing the 10 fixed Python theory questions, expected answers, and maximum marks (80 total).
* **`requirements.txt`**: The exact package dependencies required to run the ML models (`sentence-transformers`, `scikit-learn`, `numpy`, `PyPDF2`).
