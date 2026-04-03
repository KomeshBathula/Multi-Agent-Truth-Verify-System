"""
Claim Extraction Service for the Multi-Agent Truth Verifier system.

This module breaks down complex statements into atomic, independently verifiable claims.
Each claim can then be verified separately by the Evidence Agent.

Phase 4 Enhancement: Enables claim-level reasoning instead of surface-level analysis.
Fix 1: Claim filtering to limit to 5-10 claims max (merge similar, remove trivial).
"""

import re
import logging
from typing import List, Optional
from dataclasses import dataclass
from enum import Enum
from app.services.llm_service import get_llm_service

logger = logging.getLogger(__name__)

# Configuration
MAX_CLAIMS = 5  # Hard limit on claims to verify (reduced for efficiency)
TARGET_CLAIMS = 5  # Ideal number of claims
MIN_CLAIM_LENGTH = 15  # Minimum characters for a valid claim


class ClaimImportance(str, Enum):
    """Importance level of a claim for weighting in confidence calculation."""
    CRITICAL = "critical"  # Core claim, must be verified
    MAJOR = "major"        # Important supporting claim
    MINOR = "minor"        # Peripheral claim, less impact on overall truth


@dataclass
class ExtractedClaim:
    """
    Represents a single extracted claim.
    
    Attributes:
        text: The claim text
        importance: How critical this claim is to the overall argument
        index: Position in the original text (for tracking)
        parent_text: The original text this was extracted from
    """
    text: str
    importance: ClaimImportance
    index: int
    parent_text: str
    
    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "importance": self.importance.value,
            "index": self.index
        }


class ClaimExtractor:
    """
    Extracts atomic claims from complex statements.
    
    Uses LLM to intelligently break down statements into verifiable claims,
    then assigns importance weights to each claim.
    
    Example:
        Input: "Hard work leads to success but luck also matters"
        Output: [
            ExtractedClaim("Hard work leads to success", MAJOR, 0),
            ExtractedClaim("Luck also influences success", MAJOR, 1)
        ]
    """
    
    def __init__(self):
        """Initialize the claim extractor."""
        self.llm_service = get_llm_service()
        logger.info("Claim extractor initialized")
    
    def extract_claims(self, text: str, use_llm: bool = True) -> List[ExtractedClaim]:
        """
        Extract atomic claims from text.
        
        Fix 1 Enhancement: Filters claims to 5-10 max by:
        - Merging similar claims
        - Removing trivial claims
        - Keeping only factual, debatable, impactful claims
        
        Args:
            text: The text to extract claims from
            use_llm: Whether to use LLM for extraction (True) or rule-based (False)
        
        Returns:
            List[ExtractedClaim]: List of extracted claims with importance (max 10)
        """
        if not text or not text.strip():
            return []
        
        logger.info(f"Extracting claims from text ({len(text)} chars)")
        
        if use_llm:
            claims = self._extract_with_llm(text)
        else:
            claims = self._extract_rule_based(text)
        
        logger.info(f"Raw extraction: {len(claims)} claims")
        
        # Fix 1: Filter and limit claims
        filtered_claims = self._filter_claims(claims, text)
        logger.info(f"After filtering: {len(filtered_claims)} claims")
        
        # Assign importance to each claim
        claims_with_importance = self._assign_importance(filtered_claims, text)
        
        # Final limit
        if len(claims_with_importance) > MAX_CLAIMS:
            logger.warning(f"⚠️ Limiting claims from {len(claims_with_importance)} to {MAX_CLAIMS}")
            claims_with_importance = claims_with_importance[:MAX_CLAIMS]
        
        logger.info(f"Final: {len(claims_with_importance)} claims for verification")
        return claims_with_importance
    
    def _extract_with_llm(self, text: str) -> List[str]:
        """
        Use LLM to extract claims intelligently.
        
        Fix 1 Enhancement: Updated prompt to focus on important, verifiable claims
        and explicitly limit output to 5-10 claims.
        
        Args:
            text: The text to extract claims from
        
        Returns:
            List[str]: List of claim strings
        """
        system_prompt = """You are a claim extraction expert. Your job is to break down complex statements into atomic, independently verifiable claims.

CRITICAL RULES:
1. Extract ONLY 5-10 claims maximum (not more!)
2. Focus on CORE claims that are:
   - Factual (can be verified as true/false)
   - Debatable (not obvious truths)
   - Impactful (central to the argument)
3. SKIP trivial claims like:
   - Definitions or tautologies
   - Obvious facts everyone agrees on
   - Minor supporting details
4. MERGE similar claims into one
5. Each claim must be independently verifiable

OUTPUT FORMAT:
Return ONLY a numbered list of 5-10 claims:
1. [Most important claim]
2. [Second important claim]
...

Do NOT include explanations. ONLY the numbered claims (5-10 max)."""

        user_prompt = f"""Extract the 5-10 MOST IMPORTANT verifiable claims from this text:

TEXT:
{text}

Remember: 
- MAX 10 claims
- Focus on core, debatable, impactful claims
- Skip trivial or obvious statements
- Merge similar claims"""

        try:
            response = self.llm_service.call_llm(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.3,  # Low temperature for consistent extraction
                max_tokens=1000
            )
            
            # Parse the numbered list
            claims = self._parse_numbered_list(response)
            return claims
            
        except Exception as e:
            logger.error(f"LLM claim extraction failed: {e}")
            # Fallback to rule-based
            return self._extract_rule_based(text)
    
    def _extract_rule_based(self, text: str) -> List[str]:
        """
        Rule-based claim extraction (fallback).
        
        Splits on conjunctions and punctuation to find claims.
        
        Args:
            text: The text to extract claims from
        
        Returns:
            List[str]: List of claim strings
        """
        # Split on common conjunctions and punctuation
        splitters = [
            r'\s+but\s+',
            r'\s+however\s+',
            r'\s+although\s+',
            r'\s+while\s+',
            r'\s+and\s+',
            r'\s+also\s+',
            r'\s+additionally\s+',
            r'\s+furthermore\s+',
            r'\s+moreover\s+',
            r'[.;]',
        ]
        
        # Combine into single pattern
        pattern = '|'.join(splitters)
        
        # Split text
        parts = re.split(pattern, text, flags=re.IGNORECASE)
        
        # Clean and filter
        claims = []
        for part in parts:
            cleaned = part.strip()
            # Filter out very short fragments
            if len(cleaned) > 15 and not cleaned.lower().startswith(('the', 'a ', 'an ')):
                claims.append(cleaned)
        
        # If no claims extracted, use the whole text as one claim
        if not claims:
            claims = [text.strip()]
        
        return claims
    
    def _parse_numbered_list(self, response: str) -> List[str]:
        """
        Parse a numbered list from LLM response.
        
        Args:
            response: LLM response text
        
        Returns:
            List[str]: Extracted claim strings
        """
        claims = []
        lines = response.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Remove numbering (1., 2., etc. or 1), 2), etc.)
            cleaned = re.sub(r'^[\d]+[.)]\s*', '', line)
            cleaned = cleaned.strip()
            
            # Remove bullet points
            cleaned = re.sub(r'^[-*•]\s*', '', cleaned)
            cleaned = cleaned.strip()
            
            if cleaned and len(cleaned) > 5:
                claims.append(cleaned)
        
        return claims
    
    def _filter_claims(self, claims: List[str], original_text: str) -> List[str]:
        """
        Filter and deduplicate claims to 5-10 max (Fix 1).
        
        Steps:
        1. Remove trivial claims (too short, definitions, obvious)
        2. Merge similar claims
        3. Prioritize verifiable, debatable, impactful claims
        4. Return top TARGET_CLAIMS (7) or MAX_CLAIMS (10)
        
        Args:
            claims: Raw list of claim strings
            original_text: Original text for context
        
        Returns:
            List[str]: Filtered claims (5-10 max)
        """
        if len(claims) <= TARGET_CLAIMS:
            return claims  # Already within limit
        
        # Step 1: Remove trivial claims
        filtered = []
        for claim in claims:
            if self._is_trivial_claim(claim):
                logger.debug(f"Removed trivial claim: {claim[:50]}...")
                continue
            filtered.append(claim)
        
        # Step 2: Merge similar claims
        merged = self._merge_similar_claims(filtered)
        
        # Step 3: If still too many, prioritize by importance
        if len(merged) > MAX_CLAIMS:
            merged = self._prioritize_claims(merged, original_text)[:MAX_CLAIMS]
        
        return merged
    
    def _is_trivial_claim(self, claim: str) -> bool:
        """
        Check if a claim is trivial and should be skipped.
        
        Trivial claims:
        - Too short
        - Definitions (X is Y)
        - Obvious truths
        - Questions or hypotheticals
        """
        claim_lower = claim.lower().strip()
        
        # Too short
        if len(claim) < MIN_CLAIM_LENGTH:
            return True
        
        # Definitions (very simple "X is Y" statements)
        if re.match(r'^[a-z]+\s+is\s+(a|an|the)\s+\w+$', claim_lower):
            return True
        
        # Questions
        if claim.endswith('?'):
            return True
        
        # Obvious/trivial patterns
        trivial_patterns = [
            r'^(it is|this is|that is)\s+(true|false|correct|incorrect)',
            r'^(in conclusion|to summarize|in summary|overall)',
            r'^(as mentioned|as stated|as discussed)',
            r'^(the question|the topic|the issue)',
        ]
        for pattern in trivial_patterns:
            if re.match(pattern, claim_lower):
                return True
        
        # Very common filler phrases
        filler_starts = [
            'however', 'therefore', 'thus', 'hence', 'moreover',
            'furthermore', 'additionally', 'in other words'
        ]
        if any(claim_lower.startswith(f) for f in filler_starts):
            # Only trivial if very short after the filler
            rest = re.sub(r'^(however|therefore|thus|hence|moreover|furthermore|additionally|in other words)[,\s]*', '', claim_lower)
            if len(rest) < 20:
                return True
        
        return False
    
    def _merge_similar_claims(self, claims: List[str]) -> List[str]:
        """
        Merge claims that say essentially the same thing.
        
        Uses word overlap (Jaccard similarity) to detect duplicates.
        """
        if len(claims) <= TARGET_CLAIMS:
            return claims
        
        merged = []
        used = set()
        
        for i, claim in enumerate(claims):
            if i in used:
                continue
            
            # Find similar claims
            similar_indices = []
            claim_words = set(claim.lower().split())
            
            for j, other in enumerate(claims):
                if j <= i or j in used:
                    continue
                
                other_words = set(other.lower().split())
                
                # Jaccard similarity
                if claim_words and other_words:
                    intersection = len(claim_words & other_words)
                    union = len(claim_words | other_words)
                    similarity = intersection / union if union > 0 else 0
                    
                    if similarity > 0.6:  # 60% overlap = similar
                        similar_indices.append(j)
            
            # Keep the longest version (usually most complete)
            best = claim
            for j in similar_indices:
                if len(claims[j]) > len(best):
                    best = claims[j]
                used.add(j)
            
            merged.append(best)
            used.add(i)
        
        return merged
    
    def _prioritize_claims(self, claims: List[str], original_text: str) -> List[str]:
        """
        Prioritize claims by importance.
        
        Higher priority:
        - Claims with strong assertions (always, never, must)
        - Longer, more specific claims
        - Claims that appear earlier in original text
        """
        scored = []
        
        for claim in claims:
            score = 0
            claim_lower = claim.lower()
            
            # Strong assertion words = higher priority
            strong_words = ['always', 'never', 'must', 'guarantee', 'certain', 
                           'absolute', 'all', 'none', 'every', 'essential', 
                           'critical', 'proven', 'evidence shows']
            for word in strong_words:
                if word in claim_lower:
                    score += 3
            
            # Verifiable patterns = higher priority
            verifiable_patterns = ['research', 'study', 'data', 'statistics', 
                                   'percent', '%', 'evidence', 'fact']
            for pattern in verifiable_patterns:
                if pattern in claim_lower:
                    score += 2
            
            # Length bonus (more specific = better)
            score += min(len(claim) / 50, 2)
            
            # Position in original text (earlier = more important)
            pos = original_text.lower().find(claim_lower[:30])
            if pos >= 0:
                score += max(0, 3 - (pos / 200))  # Earlier = higher score
            
            scored.append((score, claim))
        
        # Sort by score descending
        scored.sort(key=lambda x: x[0], reverse=True)
        
        return [claim for _, claim in scored]
    
    def _assign_importance(self, claims: List[str], original_text: str) -> List[ExtractedClaim]:
        """
        Assign importance level to each claim.
        
        Heuristics:
        - Claims mentioned first are often more important
        - Claims with definitive language are more critical
        - Claims with qualifiers are less critical
        
        Args:
            claims: List of claim strings
            original_text: Original text for context
        
        Returns:
            List[ExtractedClaim]: Claims with importance assigned
        """
        result = []
        
        # Critical indicators
        critical_words = ['always', 'never', 'must', 'guarantee', 'certain', 'absolute', 'all', 'none', 'every']
        minor_words = ['sometimes', 'might', 'could', 'possibly', 'perhaps', 'some', 'may']
        
        for i, claim in enumerate(claims):
            claim_lower = claim.lower()
            
            # Determine importance
            if any(word in claim_lower for word in critical_words):
                importance = ClaimImportance.CRITICAL
            elif any(word in claim_lower for word in minor_words):
                importance = ClaimImportance.MINOR
            elif i == 0:  # First claim is usually the main one
                importance = ClaimImportance.MAJOR
            else:
                importance = ClaimImportance.MAJOR
            
            result.append(ExtractedClaim(
                text=claim,
                importance=importance,
                index=i,
                parent_text=original_text
            ))
        
        return result


# Global instance
_claim_extractor: Optional[ClaimExtractor] = None


def get_claim_extractor() -> ClaimExtractor:
    """Get the global claim extractor instance."""
    global _claim_extractor
    if _claim_extractor is None:
        _claim_extractor = ClaimExtractor()
    return _claim_extractor


def extract_claims(text: str, use_llm: bool = True) -> List[ExtractedClaim]:
    """
    Convenience function to extract claims.
    
    Args:
        text: The text to extract claims from
        use_llm: Whether to use LLM (default True)
    
    Returns:
        List[ExtractedClaim]: Extracted claims
    """
    extractor = get_claim_extractor()
    return extractor.extract_claims(text, use_llm)
