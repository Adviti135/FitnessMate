import json
import difflib
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class FitnessChatbot:
    def __init__(self, data_path='data/'):
        self.data_path = data_path
        self.qa_data = []
        self.workouts_data = []
        self.vectorizer = None
        self.X = None
        self.corpus = []
        self.load_data()

    def load_data(self):
        """Load fitness_qa.json and workouts.json."""
        qa_path = os.path.join(self.data_path, 'fitness_qa.json')
        workouts_path = os.path.join(self.data_path, 'workouts.json')
        
        with open(qa_path, 'r') as f:
            self.qa_data = json.load(f)
        
        with open(workouts_path, 'r') as f:
            self.workouts_data = json.load(f)
        
        # Build corpus for TF-IDF
        self.corpus = [item['question'] for item in self.qa_data]
        for item in self.qa_data:
            self.corpus.extend(item['examples'])
        
        self.vectorizer = TfidfVectorizer(ngram_range=(1,2), stop_words='english')
        self.X = self.vectorizer.fit_transform(self.corpus)

    def get_response(self, user_text, method="tfidf"):
        """Return dict: {"answer": str, "source_id": id, "confidence": float}"""
        user_text = user_text.lower().strip()
        
        # Check for workout commands
        if any(word in user_text for word in ['checklist', 'workout', 'daily', 'today']):
            workout = self.get_workout()
            return {
                "answer": f"Here's your daily workout:\n{json.dumps(workout, indent=2)}",
                "source_id": None,
                "confidence": 1.0
            }
        
        if method == "difflib":
            return self._difflib_match(user_text)
        elif method == "tfidf":
            return self._tfidf_match(user_text)
        else:
            raise ValueError("Method must be 'difflib' or 'tfidf'")

    def _difflib_match(self, user_text):
        """Difflib matcher."""
        choices = [item['question'] for item in self.qa_data]
        for item in self.qa_data:
            choices.extend(item['examples'])
        
        match = difflib.get_close_matches(user_text, choices, n=1, cutoff=0.6)
        if match:
            matched_text = match[0]
            confidence = difflib.SequenceMatcher(None, user_text, matched_text).ratio()
            
            # Find the canonical id
            source_id = None
            for item in self.qa_data:
                if matched_text == item['question'] or matched_text in item['examples']:
                    source_id = item['id']
                    answer = item['answers'][0]
                    break
            
            return {"answer": answer, "source_id": source_id, "confidence": confidence}
        else:
            return self._fallback()

    def _tfidf_match(self, user_text):
        """TF-IDF + cosine similarity matcher."""
        qv = self.vectorizer.transform([user_text])
        sims = cosine_similarity(qv, self.X)[0]
        idx = np.argmax(sims)
        confidence = sims[idx]
        
        if confidence < 0.45:
            return self._fallback()
        
        matched_text = self.corpus[idx]
        
        # Find the canonical id
        source_id = None
        for item in self.qa_data:
            if matched_text == item['question'] or matched_text in item['examples']:
                source_id = item['id']
                answer = item['answers'][0]
                break
        
        return {"answer": answer, "source_id": source_id, "confidence": confidence}

    def _fallback(self):
        """Fallback response with suggestions."""
        suggestions = np.random.choice([item['question'] for item in self.qa_data], 3, replace=False)
        answer = "Sorry, I don't know that yet. Try asking about workouts, calories, or form. Suggestions: " + ", ".join(suggestions)
        return {"answer": answer, "source_id": None, "confidence": 0.0}

    def get_workout(self, level=None):
        """Return a workout JSON. Default to beginner if level not specified."""
        if level:
            candidates = [w for w in self.workouts_data if w['level'] == level]
        else:
            candidates = [w for w in self.workouts_data if w['level'] == 'beginner']
        
        if not candidates:
            candidates = self.workouts_data  # Fallback to any
        
        return np.random.choice(candidates)

    def update_history(self, user_text, bot_text):
        """Append to chat_history.txt."""
        with open('chat_history.txt', 'a') as f:
            f.write(f"User: {user_text}\nBot: {bot_text}\n\n")