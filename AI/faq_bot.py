import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import string
import warnings

warnings.filterwarnings('ignore')

# Download required NLTK data quietly
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet', quiet=True)

try:
    nltk.data.find('corpora/omw-1.4')
except LookupError:
    nltk.download('omw-1.4', quiet=True)

# Define the FAQ dictionary with the provided questions
faq_data = {
    "hello":"Hello, how can I help you?",
    "hey":"Hey, how can I help you?",
    "How do I enroll in a course?": "To enroll in a course, navigate to the course page and click the 'Enroll Now' button. You will be prompted to log in or create an account.",
    "Will I get lifetime access?": "Yes! Once you enroll in a course, you get lifetime access to all its video materials and resources.",
    "How do I create an account?": "You can create an account by clicking the 'Sign Up' button at the top right corner of our homepage and filling in your details.",
    "I forgot my password.": "Click on 'Forgot Password' on the login page. Enter your registered email address, and we will send you a password reset link.",
    "How do I submit assignments?": "Go to the course dashboard, select the assignment, upload your completed file, and click 'Submit'.",
    "What file formats are allowed?": "We usually accept PDF files. Please check the specific assignment instructions for allowed formats.",
    "How are assignments evaluated?": "Assignments are evaluated by our AI evaluator or course instructors based on the provided rubrics. You will receive a score and feedback.",
    "How do I get my certificate?": "Once you complete all video modules and pass the required assignments/quizzes, your certificate will be generated automatically.",
    "Can I download my certificate?": "Yes, you can download your certificate from the 'My Certificates' section in your dashboard.",
    "good morning": "Good morning! How can I help you today?",
    "good afternoon": "Good afternoon! How can I help you today?",
    "good evening": "Good evening! How can I assist you?",
    "thanks": "You're welcome! Let me know if you need anything else.",
    "thank you": "You're welcome! Let me know if you have any other questions.",
    "bye": "Goodbye! Have a great day learning with Eduvision.",

}

questions = list(faq_data.keys())
answers = list(faq_data.values())

# Setup NLTK Lemmatizer
lemmer = nltk.stem.WordNetLemmatizer()

def LemTokens(tokens):
    return [lemmer.lemmatize(token) for token in tokens]

remove_punct_dict = dict((ord(punct), None) for punct in string.punctuation)

def LemNormalize(text):
    return LemTokens(nltk.word_tokenize(text.lower().translate(remove_punct_dict)))

def generate_response(user_input):
    """Generates a response based on cosine similarity with existing questions."""
    user_input = user_input.lower()
    
    # Add user input to the list of questions temporarily to vectorize together
    questions.append(user_input)
    
    # Vectorize using TF-IDF
    TfidfVec = TfidfVectorizer(tokenizer=LemNormalize, stop_words='english')
    tfidf = TfidfVec.fit_transform(questions)
    
    # Calculate cosine similarity between user input (last element) and all other questions
    vals = cosine_similarity(tfidf[-1], tfidf)
    
    # Get the index of the most similar question (excluding the last element itself)
    idx = vals.argsort()[0][-2]
    
    # Flatten the array to get the similarity scores and find the highest score
    flat = vals.flatten()
    flat.sort()
    req_tfidf = flat[-2]
    
    # Remove user input from questions list to restore original state
    questions.pop()
    
    # Threshold for understanding the question
    if req_tfidf < 0.2:
        return "I am sorry! I don't quite understand that. Please try asking in a different way or contact our human support team."
    else:
        return answers[idx]

def start_chat():
    print("="*60)
    print("Eduvision Support Bot: Hello! I am here to answer your questions about our platform.")
    print("You can ask about enrollments, accounts, assignments, or certificates.")
    print("Type 'bye', 'exit', or 'quit' to end the chat.")
    print("="*60)
    
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ['bye', 'exit', 'quit']:
            print("Eduvision Support Bot: Goodbye! Have a great time learning.")
            break
        else:
            response = generate_response(user_input)
            print(f"Eduvision Support Bot: {response}")

if __name__ == "__main__":
    start_chat()
