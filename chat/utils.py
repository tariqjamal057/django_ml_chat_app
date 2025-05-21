import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from chat.models import AbusiveWord

tokenizer = AutoTokenizer.from_pretrained("unitary/toxic-bert")
model = AutoModelForSequenceClassification.from_pretrained("unitary/toxic-bert")


class AbusiveWordChecker:
    def __init__(self, word, ml_check_threshold=0.3):
        self.word = word
        self.tokenizer = tokenizer
        self.model = model
        self.threshold = ml_check_threshold
        self.abusive_model = AbusiveWord

    def ml_check(self) -> bool:
        try:
            inputs = self.tokenizer(self.word, return_tensors="pt", truncation=True)
            with torch.no_grad():
                outputs = self.model(**inputs)
                scores = torch.sigmoid(outputs.logits)[0].numpy()

            return any(score > self.threshold for score in scores)
        except Exception as e:
            print("ML model error:", e)
            return False

    def static_check(self) -> bool:
        try:
            self.abusive_model.objects.get(word=self.word)
            return True
        except self.abusive_model.DoesNotExist:
            return False

    def check(self) -> bool:
        return self.ml_check() or self.static_check()
