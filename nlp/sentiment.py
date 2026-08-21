import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

class FinBERTSentimentScorer:
    def __init__(self):
        self.model_name = "ProsusAI/finbert"
        self.device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name).to(self.device)
        self.model.eval()

    def score_text(self, text: str) -> float:
        """Scores text from -1.0 (negative) to +1.0 (positive). Neutral yields ~0.0."""
        inputs = self.tokenizer(
            text, 
            return_tensors="pt", 
            truncation=True, 
            max_length=512, 
            padding=True
        ).to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=-1)[0]

        # FinBERT labels: [positive (0), negative (1), neutral (2)]
        pos_prob = probs[0].item()
        neg_prob = probs[1].item()
        
        # Net direction weighted by directional certainty
        return float(pos_prob - neg_prob)
