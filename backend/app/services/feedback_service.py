class FeedbackService:

    def adjust_confidence(self, base_confidence, feedback_score):
        adjusted = base_confidence + (feedback_score * 0.1)
        return max(0.0, min(1.0, adjusted))