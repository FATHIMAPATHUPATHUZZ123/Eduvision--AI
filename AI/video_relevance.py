import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Standard stop words to ignore when comparing keywords
STOP_WORDS = {
    'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and', 'any', 'are', 'arent',
    'as', 'at', 'be', 'because', 'been', 'before', 'being', 'below', 'between', 'both', 'but', 'by',
    'cant', 'cannot', 'could', 'couldnt', 'did', 'didnt', 'do', 'does', 'doesnt', 'doing', 'dont', 'down',
    'during', 'each', 'few', 'for', 'from', 'further', 'had', 'hadnt', 'has', 'hasnt', 'have', 'havent',
    'having', 'he', 'hed', 'hell', 'hes', 'her', 'here', 'heres', 'hers', 'herself', 'him', 'himself',
    'his', 'how', 'hows', 'i', 'id', 'ill', 'im', 'ive', 'if', 'in', 'into', 'is', 'isnt', 'it', 'its',
    'itself', 'lets', 'me', 'more', 'most', 'mustnt', 'my', 'myself', 'no', 'nor', 'not', 'of', 'off',
    'on', 'once', 'only', 'or', 'other', 'ought', 'our', 'ours', 'ourselves', 'out', 'over', 'own', 'same',
    'shant', 'she', 'shed', 'shell', 'shes', 'should', 'shouldnt', 'so', 'some', 'such', 'than', 'that',
    'thats', 'the', 'their', 'theirs', 'them', 'themselves', 'then', 'there', 'theres', 'these', 'they',
    'theyd', 'theyll', 'theyre', 'theyve', 'this', 'those', 'through', 'to', 'too', 'under', 'until',
    'up', 'very', 'was', 'wasnt', 'we', 'wed', 'well', 'were', 'weve', 'werent', 'what', 'whats', 'when',
    'whens', 'where', 'wheres', 'which', 'while', 'who', 'whos', 'whom', 'why', 'whys', 'with', 'wont',
    'would', 'wouldnt', 'you', 'youd', 'youll', 'youre', 'youve', 'your', 'yours', 'yourself', 'yourselves'
}

# Standard introductory / generic terms that are automatically allowed
GENERIC_TERMS = {
    'intro', 'introduction', 'getting started', 'setup', 'installation', 'install', 'welcome',
    'overview', 'conclusion', 'outro', 'summary', 'wrap up', 'next steps', 'hello', 'demo', 'preview',
    'lesson 1', 'lesson 2', 'lesson 3', 'lecture 1', 'lecture 2', 'lecture 3', 'part 1', 'part 2'
}

def verify_video_relevance(video_title, video_filename, course_title, course_description, course_category):
    """
    Verifies if a video lecture upload is relevant to its parent course.
    Returns: (is_relevant, reason)
    """
    video_title_clean = video_title.strip().lower()
    video_filename_clean = os.path.splitext(video_filename)[0].strip().lower()
    video_filename_clean = re.sub(r'[^a-zA-Z0-9\s]', ' ', video_filename_clean) # replace symbols with space

    # 1. Check for generic terms first (highly likely to be general intros/outros)
    for term in GENERIC_TERMS:
        if term in video_title_clean or term in video_filename_clean:
            return True, f"Allowed as a generic/introductory term ('{term}')."

    # Clean description and category
    course_title_clean = course_title.strip().lower()
    course_desc_clean = course_description.strip().lower() if course_description else ""
    course_cat_clean = course_category.strip().lower() if course_category else ""

    # 2. Direct keyword matching / overlap fallback
    # Tokenize video title and filename into unique words
    video_words = set(re.findall(r'[a-zA-Z0-9]+', video_title_clean + " " + video_filename_clean))
    video_words = {w for w in video_words if w not in STOP_WORDS and len(w) > 1}

    course_text = course_title_clean + " " + course_desc_clean + " " + course_cat_clean
    course_words = set(re.findall(r'[a-zA-Z0-9]+', course_text))
    course_words = {w for w in course_words if w not in STOP_WORDS and len(w) > 1}

    # If there is direct word overlap, it's relevant!
    overlap = video_words.intersection(course_words)
    if len(overlap) > 0:
        return True, f"Relevant due to direct keyword overlap: {list(overlap)[:3]}."

    # 3. TF-IDF Cosine Similarity
    # Build text representation of video and course
    video_text = video_title_clean + " " + video_filename_clean
    
    # We compare the video text with the course text
    corpus = [course_text, video_text]
    try:
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf = vectorizer.fit_transform(corpus)
        sim = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
        
        # A threshold of 0.05 is usually very lenient but filters out completely unrelated content
        THRESHOLD = 0.05
        if sim >= THRESHOLD:
            return True, f"Relevant based on content similarity score ({sim:.3f})."
        else:
            return False, f"Similarity score ({sim:.3f}) is below the required relevance threshold ({THRESHOLD})."
    except Exception as e:
        # Fallback in case TF-IDF fails (e.g. empty vocabulary)
        return False, f"Verification failed to establish connection. (Error: {str(e)})"
