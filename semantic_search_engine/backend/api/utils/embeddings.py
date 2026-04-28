import math
from collections import Counter

class EmbeddingsManager:

    @staticmethod
    def text_to_vector(text):
        words = text.lower().split()
        return Counter(words)

    @staticmethod
    def get_embedding(text):
        try:
            return EmbeddingsManager.text_to_vector(text)
        except Exception as e:
            print("Embedding error:", str(e))
            return None

    @staticmethod
    def cosine_similarity(vec1, vec2):
        try:
            # Intersection words
            intersection = set(vec1.keys()) & set(vec2.keys())

            numerator = sum([vec1[x] * vec2[x] for x in intersection])

            sum1 = sum([v**2 for v in vec1.values()])
            sum2 = sum([v**2 for v in vec2.values()])

            denominator = math.sqrt(sum1) * math.sqrt(sum2)

            if not denominator:
                return 0.0

            return float(numerator) / denominator

        except Exception as e:
            print("Similarity error:", str(e))
            return 0.0