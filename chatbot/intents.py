"""
Intent matching and local knowledge base management for NexaBot.
Performs deterministic, rule-based NLP using token overlap, pattern matching,
and keyword scoring. Completely offline with zero cloud API dependency.
"""

import logging
from pathlib import Path
import random
from typing import Any, Dict, List, Optional, Tuple

from utils.helpers import load_json_file, normalize_text, save_json_file, tokenize

logger = logging.getLogger(__name__)


class IntentMatcher:
    """
    Evaluates user input against a local rule-based intent database.
    Calculates similarity scores based on exact matches, phrase inclusions,
    Jaccard token overlap, and keyword density.
    """

    CONFIDENCE_THRESHOLD = 0.35

    def __init__(self, intents_file_path: Path):
        self.file_path = Path(intents_file_path)
        self.intents: Dict[str, Dict[str, Any]] = {}
        self.load_intents()

    def load_intents(self) -> bool:
        """Loads or reloads the intents JSON database from disk."""
        data = load_json_file(self.file_path, default=None)
        if isinstance(data, dict):
            self.intents = data
            logger.info(f"Loaded {len(self.intents)} intents from {self.file_path}")
            return True
        logger.warning(f"Could not load valid intents from {self.file_path}")
        return False

    def match(self, user_input: str) -> Tuple[str, float]:
        """
        Calculates the best matching intent and confidence score for user input.
        
        Returns:
            Tuple[str, float]: (Matched intent name, Confidence score between 0.0 and 1.0)
        """
        normalized_input = normalize_text(user_input, keep_math_symbols=False)
        if not normalized_input:
            return "unknown", 0.0

        user_tokens = set(tokenize(normalized_input))
        best_intent = "unknown"
        best_score = 0.0

        for intent_name, intent_data in self.intents.items():
            if intent_name == "unknown":
                continue

            patterns: List[str] = intent_data.get("patterns", [])
            keywords: List[str] = intent_data.get("keywords", [])

            intent_max_score = 0.0

            # 1. Evaluate patterns
            for pattern in patterns:
                norm_pattern = normalize_text(pattern, keep_math_symbols=False)
                if not norm_pattern:
                    continue

                # A. Exact Match (Highest confidence)
                if normalized_input == norm_pattern:
                    intent_max_score = max(intent_max_score, 1.0)
                    break

                # B. Substring containment
                if norm_pattern in normalized_input:
                    # Longer matching sub-phrases give higher scores
                    ratio = len(norm_pattern) / len(normalized_input)
                    substring_score = 0.70 + (0.25 * min(1.0, ratio))
                    intent_max_score = max(intent_max_score, substring_score)
                elif normalized_input in norm_pattern:
                    ratio = len(normalized_input) / len(norm_pattern)
                    substring_score = 0.65 + (0.25 * min(1.0, ratio))
                    intent_max_score = max(intent_max_score, substring_score)

                # C. Token-level Jaccard similarity
                pattern_tokens = set(tokenize(norm_pattern))
                if pattern_tokens and user_tokens:
                    intersection = user_tokens.intersection(pattern_tokens)
                    union = user_tokens.union(pattern_tokens)
                    jaccard = len(intersection) / len(union) if union else 0.0
                    intent_max_score = max(intent_max_score, jaccard * 0.85)

            # 2. Keyword density bonus
            if keywords and user_tokens:
                matched_keywords = sum(1 for kw in keywords if kw.lower() in user_tokens)
                if matched_keywords > 0:
                    kw_ratio = matched_keywords / len(keywords)
                    keyword_bonus = min(0.20, kw_ratio * 0.25)
                    intent_max_score = min(1.0, intent_max_score + keyword_bonus)

            # Track global best intent
            if intent_max_score > best_score:
                best_score = intent_max_score
                best_intent = intent_name

        # Enforce confidence threshold
        if best_score < self.CONFIDENCE_THRESHOLD:
            return "unknown", best_score

        return best_intent, best_score

    def get_response(self, intent_name: str, **placeholders) -> str:
        """
        Retrieves a randomized response for the given intent and fills
        any format placeholders (e.g. {time}, {date}, {name}).
        """
        intent_data = self.intents.get(intent_name)
        if not intent_data or not intent_data.get("responses"):
            fallback_data = self.intents.get("unknown", {})
            responses = fallback_data.get("responses", ["I'm not sure how to answer that yet."])
        else:
            responses = intent_data["responses"]

        template = random.choice(responses)
        try:
            return template.format(**placeholders)
        except Exception:
            return template

    def add_intent_rule(self, intent_name: str, pattern: str, response: str) -> bool:
        """
        Dynamically expands the local knowledge base by adding a new pattern
        and response to an intent, then persisting changes to data/intents.json.
        """
        clean_intent = intent_name.strip().lower().replace(" ", "_")
        clean_pattern = pattern.strip()
        clean_response = response.strip()

        if not clean_intent or not clean_pattern or not clean_response:
            return False

        if clean_intent not in self.intents:
            self.intents[clean_intent] = {
                "patterns": [clean_pattern],
                "responses": [clean_response],
                "keywords": [w for w in clean_pattern.lower().split() if len(w) > 3],
            }
        else:
            if clean_pattern not in self.intents[clean_intent]["patterns"]:
                self.intents[clean_intent]["patterns"].append(clean_pattern)
            if clean_response not in self.intents[clean_intent]["responses"]:
                self.intents[clean_intent]["responses"].append(clean_response)

        # Save to local JSON
        return save_json_file(self.file_path, self.intents)
