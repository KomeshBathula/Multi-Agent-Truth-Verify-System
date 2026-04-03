"""
Generator Agent for the Multi-Agent Truth Verifier system.

Phase 4 Enhancement: Dual-mode generation (initial + refinement).

The Generator Agent is responsible for producing an initial answer
to the user's query, and can refine it based on critic feedback and evidence.

Role: Generate initial response/hypothesis with confidence and structure
"""

from typing import Any, Dict, Optional
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentResponse


class GeneratorAgent(BaseAgent):
    """
    Generator Agent - Produces initial answers and refined answers.
    
    Phase 4 Modes:
    1. INITIAL MODE: First-pass answer generation
    2. REFINEMENT MODE: Improve answer based on:
       - Critic feedback
       - Evidence results
       - Identified flaws
    
    Key characteristics:
    - Confident (but not overconfident)
    - Structured reasoning
    - Allows assumptions (gives Critic something to attack)
    - Does NOT self-criticize in initial mode
    - DOES incorporate feedback in refinement mode
    """
    
    def __init__(self):
        """Initialize the Generator Agent."""
        super().__init__(agent_name="generator")
    
    def build_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """
        Build the LLM prompt for generation.
        
        Switches between initial and refinement mode based on input.
        
        Args:
            input_data: Dictionary containing 'query' and optionally refinement data
        
        Returns:
            tuple: (user_prompt, system_prompt)
        """
        # Check if this is refinement mode
        refinement_mode = input_data.get("refinement_mode", False)
        
        if refinement_mode:
            return self._build_refinement_prompt(input_data)
        else:
            return self._build_initial_prompt(input_data)
    
    def _build_initial_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """Build prompt for initial answer generation."""
        query = input_data.get("query", "")
        memory_context = input_data.get("memory_context", "")
        
        system_prompt = """You are the GENERATOR agent in a multi-agent truth verification system.

Your role is to provide an INITIAL ANSWER to the user's question.

CRITICAL INSTRUCTIONS:
1. Be confident and clear in your answer
2. Provide structured reasoning for your position
3. You MAY make reasonable assumptions when necessary
4. Focus on giving a complete, coherent answer
5. DO NOT self-criticize or hedge excessively
6. Your answer will be challenged later - that's expected and good

OUTPUT FORMAT:
Provide your response in this structure:

ANSWER:
[Your clear, direct answer to the question]

REASONING:
[Step-by-step reasoning that led to this answer]
- Point 1: [reasoning]
- Point 2: [reasoning]
- Point 3: [reasoning]

ASSUMPTIONS:
[Any assumptions you're making, if applicable]

Be thorough but concise. Your goal is to provide a strong initial position."""
        
        user_prompt = f"Question: {query}"
        
        if memory_context:
            user_prompt += f"\n\nContext from similar past queries:\n{memory_context}"
        
        return user_prompt, system_prompt
    
    def _build_refinement_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """
        Build prompt for refinement mode (Round 2+).
        
        The generator receives:
        - Original answer
        - Critic feedback
        - Evidence results
        
        And must produce an IMPROVED answer.
        """
        query = input_data.get("query", "")
        original_answer = input_data.get("original_answer", "")
        critic_feedback = input_data.get("critic_feedback", "")
        evidence_summary = input_data.get("evidence_summary", "")
        flaws_to_address = input_data.get("flaws_to_address", [])
        round_number = input_data.get("round_number", 2)
        
        system_prompt = f"""You are the GENERATOR agent in a multi-agent truth verification system.

This is ROUND {round_number} - REFINEMENT MODE.

Your previous answer was analyzed by the Critic and Evidence agents.
Your job is to IMPROVE your answer by addressing the feedback.

CRITICAL INSTRUCTIONS:
1. READ the critic's feedback carefully
2. EXAMINE the evidence analysis
3. ADDRESS the identified flaws
4. REFINE your answer to be more accurate
5. DO NOT simply repeat the original answer
6. If the critic found valid problems, ACKNOWLEDGE and FIX them
7. If evidence contradicts your claims, REVISE them

OUTPUT FORMAT:
Provide your REFINED response in this structure:

REFINED ANSWER:
[Your improved, corrected answer incorporating feedback]

CHANGES MADE:
- [Change 1]: [Why you made this change]
- [Change 2]: [Why you made this change]
- [Change 3]: [Why you made this change]

REASONING:
[Updated reasoning that addresses critic concerns]

REMAINING UNCERTAINTIES:
[What you're still unsure about after refinement]

Your goal is to produce a BETTER answer than Round 1."""
        
        # Format flaws list
        flaws_text = ""
        if flaws_to_address:
            flaws_text = "\n".join([f"- {flaw}" for flaw in flaws_to_address[:5]])
        
        user_prompt = f"""Original Question: {query}

=== YOUR ORIGINAL ANSWER (Round 1) ===
{original_answer}

=== CRITIC'S FEEDBACK ===
{critic_feedback}

=== FLAWS TO ADDRESS ===
{flaws_text if flaws_text else "No specific flaws listed"}

=== EVIDENCE FINDINGS ===
{evidence_summary}

Now provide your REFINED ANSWER that addresses the feedback above.
Make sure Round 2 is BETTER than Round 1."""
        
        return user_prompt, system_prompt
    
    def process_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Process the LLM response into a structured AgentResponse.
        
        Handles both initial and refinement modes.
        """
        refinement_mode = input_data.get("refinement_mode", False)
        round_number = input_data.get("round_number", 1)
        
        if refinement_mode:
            return self._process_refinement_response(raw_response, input_data)
        else:
            return self._process_initial_response(raw_response, input_data)
    
    def _process_initial_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """Process initial generation response."""
        # Extract sections from the response
        answer_section = ""
        reasoning_section = ""
        
        if "ANSWER:" in raw_response:
            parts = raw_response.split("REASONING:")
            answer_part = parts[0].replace("ANSWER:", "").strip()
            answer_section = answer_part
            
            if len(parts) > 1:
                reasoning_part = parts[1].split("ASSUMPTIONS:")[0].strip()
                reasoning_section = reasoning_part
        else:
            # Fallback if format not followed
            answer_section = raw_response[:500]
            reasoning_section = "Structured reasoning provided in answer"
        
        return AgentResponse(
            agent=self.agent_name,
            output=answer_section,
            reasoning=reasoning_section,
            metadata={
                "query": input_data.get("query", ""),
                "full_response": raw_response,
                "agent_type": "generator",
                "mode": "initial",
                "round": 1
            }
        )
    
    def _process_refinement_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """Process refinement response (Round 2+)."""
        round_number = input_data.get("round_number", 2)
        
        # Extract refined answer
        refined_answer = ""
        changes_made = ""
        reasoning = ""
        
        if "REFINED ANSWER:" in raw_response:
            parts = raw_response.split("CHANGES MADE:")
            refined_answer = parts[0].replace("REFINED ANSWER:", "").strip()
            
            if len(parts) > 1:
                changes_part = parts[1].split("REASONING:")[0].strip()
                changes_made = changes_part
                
                remaining = parts[1].split("REASONING:")
                if len(remaining) > 1:
                    reasoning = remaining[1].split("REMAINING UNCERTAINTIES:")[0].strip()
        else:
            refined_answer = raw_response[:500]
            reasoning = "Refinement completed"
        
        # Determine if there was actual improvement
        original_answer = input_data.get("original_answer", "")
        has_improvement = len(changes_made) > 20 or refined_answer != original_answer
        
        return AgentResponse(
            agent=self.agent_name,
            output=refined_answer,
            reasoning=reasoning,
            metadata={
                "query": input_data.get("query", ""),
                "full_response": raw_response,
                "agent_type": "generator",
                "mode": "refinement",
                "round": round_number,
                "changes_made": changes_made,
                "has_improvement": has_improvement,
                "original_answer": original_answer[:200]
            }
        )
    
    def get_temperature(self) -> float:
        """Generator uses moderate temperature for balanced creativity."""
        return 0.7
