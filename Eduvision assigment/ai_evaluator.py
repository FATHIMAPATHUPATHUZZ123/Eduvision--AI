import json
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import re
from difflib import SequenceMatcher

class AIEvaluationSystem:
    def __init__(self, nlp_model_name='all-MiniLM-L6-v2'):
        """
        Initialize the Evaluation System with a pre-trained NLP model.
        We use 'all-MiniLM-L6-v2' as it is fast and excellent for semantic similarity.
        """
        print(f"Loading NLP Model '{nlp_model_name}'...")
        self.nlp_model = SentenceTransformer(nlp_model_name)
        print("Model loaded successfully.")

    def calculate_semantic_similarity(self, expected_answer, student_answer):
        """
        Calculates semantic similarity using cosine similarity between embeddings.
        This handles paraphrased answers.
        """
        embeddings = self.nlp_model.encode([expected_answer, student_answer])
        similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
        return float(similarity)

    def check_plagiarism(self, student_answer, expected_answer):
        """
        Plagiarism check using sequence matching for exact string overlaps.
        Returns the similarity ratio.
        """
        # A simple ratio of exact matching sequences
        similarity_ratio = SequenceMatcher(None, expected_answer.lower(), student_answer.lower()).ratio()
        return similarity_ratio

    def find_matching_rubric_question(self, student_question, rubric_questions):
        """
        Compares student_question to all rubric_questions and returns the question_no
        of the most similar question.
        """
        if not student_question or not rubric_questions:
            return None
        
        # Extract question texts from the rubric
        rubric_texts = [q["question"] for q in rubric_questions]
        
        # Encode student question and rubric questions
        embeddings = self.nlp_model.encode([student_question] + rubric_texts)
        
        # Calculate cosine similarity between the student question and all rubric questions
        similarities = cosine_similarity([embeddings[0]], embeddings[1:])[0]
        
        # Find the best match
        best_idx = int(np.argmax(similarities))
        best_score = float(similarities[best_idx])
        
        # Return matched question number if similarity is above threshold (e.g. 0.6)
        if best_score >= 0.6:
            return rubric_questions[best_idx]["question_no"]
        return None

    def evaluate_answer(self, question_no, question, expected_answer, student_answer, max_marks):
        """
        Evaluates a single answer using the NLP model.
        """
        # 1. Check for missing answer
        if not student_answer or len(student_answer.strip()) < 5:
            return {
                "question_no": question_no,
                "marks_awarded": 0,
                "feedback": "Answer missing or too short.",
                "plagiarism_detected": False
            }

        # 2. Semantic Similarity Score
        similarity_score = self.calculate_semantic_similarity(expected_answer, student_answer)

        # 3. Plagiarism Check
        plagiarism_ratio = self.check_plagiarism(student_answer, expected_answer)
        is_plagiarized = False

        # 4. Calculate base marks based on semantic similarity
        # Thresholds for grading
        if similarity_score >= 0.85:
            base_marks = max_marks # Full marks for high conceptual accuracy
            feedback = "Excellent! The concept is perfectly explained with clear terminology."
        elif similarity_score >= 0.70:
            base_marks = max_marks * 0.75 # Partial marks
            feedback = "Good answer, but lacks some completeness or precision in terminology."
        elif similarity_score >= 0.50:
            base_marks = max_marks * 0.50 # Partial marks
            feedback = "Partially correct. The core concept is somewhat understood but missing important points."
        else:
            base_marks = 0 # Irrelevant or incorrect
            feedback = "Incorrect concept or highly irrelevant content."

        # 5. Apply Plagiarism Rules
        if plagiarism_ratio > 0.80:
            marks_awarded = 0
            feedback = f"{feedback} [⚠️ Submission is under review by admin team due to severe plagiarism (>80% match).]"
            is_plagiarized = True
        elif plagiarism_ratio >= 0.60:
            marks_awarded = base_marks * 0.25 # Minimal marks
            feedback = f"{feedback} [⚠️ Submission is under review by admin team due to high plagiarism (60-80% match).]"
            is_plagiarized = True
        else:
            marks_awarded = base_marks
            # Normal evaluation, common technical definitions (<60% match) are not unfairly penalized.

        return {
            "question_no": question_no,
            "marks_awarded": round(marks_awarded, 1),
            "feedback": feedback,
            "plagiarism_detected": is_plagiarized
        }

    def evaluate_assignment(self, assignment_data):
        """
        Main evaluation pipeline that takes structured input and returns JSON output.
        """
        total_questions = len(assignment_data["questions"])
        total_marks_available = sum([q["max_marks"] for q in assignment_data["questions"]])
        total_marks_obtained = 0
        evaluations = []

        for q in assignment_data["questions"]:
            eval_result = self.evaluate_answer(
                question_no=q["question_no"],
                question=q["question"],
                expected_answer=q["expected_answer"],
                student_answer=q["student_answer"],
                max_marks=q["max_marks"]
            )
            total_marks_obtained += eval_result["marks_awarded"]
            evaluations.append(eval_result)

        percentage = (total_marks_obtained / total_marks_available) * 100

        # Overall feedback based on percentage
        if percentage >= 80:
            overall_feedback = "Excellent performance. Concepts are very clear."
        elif percentage >= 60:
            overall_feedback = "Good attempt. Need to brush up on a few specific topics for completeness."
        else:
            overall_feedback = "Needs improvement. Recommend reviewing the core Python concepts and terminology."

        # Construct final JSON output
        output = {
            "total_questions": total_questions,
            "total_marks": total_marks_available,
            "marks_obtained": round(total_marks_obtained, 1),
            "percentage": f"{round(percentage, 2)}%",
            "question_wise_evaluation": evaluations,
            "overall_feedback": overall_feedback
        }

        return json.dumps(output, indent=2)

# ==========================================
# EXAMPLE USAGE
# ==========================================
if __name__ == "__main__":
    # Sample input data structure matching the user's requirements
    sample_assignment = {
        "questions": [
            {
                "question_no": 1,
                "question": "Explain the difference between a list and a tuple in Python.",
                "expected_answer": "A list is mutable, meaning it can be changed after creation, and uses square brackets []. A tuple is immutable, meaning it cannot be changed, and uses parentheses ().",
                "student_answer": "Lists can be modified and use square brackets. Tuples can't be changed once created and use normal brackets.",
                "max_marks": 8
            },
            {
                "question_no": 2,
                "question": "What is exception handling in Python?",
                "expected_answer": "Exception handling allows the program to handle errors gracefully using try, except, finally, and raise blocks. It prevents the program from crashing.",
                "student_answer": "Exception handling allows the program to handle errors gracefully using try, except, finally, and raise blocks. It prevents the program from crashing.", # Plagiarized / Exact match
                "max_marks": 8
            },
            {
                "question_no": 3,
                "question": "Describe the concept of Object-Oriented Programming (OOP) in Python.",
                "expected_answer": "OOP is a programming paradigm based on objects and classes. Key principles include encapsulation, inheritance, polymorphism, and abstraction.",
                "student_answer": "Python has loops like while and for to iterate over items.", # Irrelevant answer
                "max_marks": 8
            }
        ]
    }

    # Initialize evaluator and run
    evaluator = AIEvaluationSystem()
    json_report = evaluator.evaluate_assignment(sample_assignment)
    
    print("\n--- FINAL EVALUATION REPORT (JSON) ---")
    print(json_report)
