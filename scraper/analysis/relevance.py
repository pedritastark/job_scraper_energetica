from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .profile import ACADEMIC_PROFILE

class RelevanceScorer:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english') # English stop words work decent for mixed text, or use spanish list
        # Pre-compute profile vector
        self.profile_vector = self.vectorizer.fit_transform([ACADEMIC_PROFILE])

    def score(self, job_description: str) -> int:
        if not job_description:
            return 0
        
        try:
            job_vector = self.vectorizer.transform([job_description])
            similarity = cosine_similarity(self.profile_vector, job_vector)[0][0]
            return int(similarity * 100)
        except:
            return 0
