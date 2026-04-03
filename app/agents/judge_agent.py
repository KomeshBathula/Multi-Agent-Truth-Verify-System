"""
Judge Agent for the Multi-Agent Truth Verifier system.

The Judge Agent synthesizes all previous agent outputs into a final,
balanced response with a confidence score.

Role: Synthesize all inputs, make final decision, assign confidence score
MUST NOT blindly trust Generator - MUST consider Critic seriously
"""

from typing import Any, Dict, Optional
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentResponse


class JudgeAgent(BaseAgent):
    """
    Judge Agent - Synthesizes final answer from all agent outputs.
    
    This agent reviews outputs from Generator, Critic, and Evidence agents
    to produce a balanced, well-reasoned final answer with confidence score.
    
    CRITICAL RULES:
    - MUST NOT blindly trust the Generator
    - MUST seriously consider the Critic's points
    - MUST weigh Evidence objectively
    - MUST provide honest confidence scores
    - MUST correct Generator when wrong
    - MUST acknowledge when answer is uncertain
    
    This agent provides the FINAL WORD after considering all perspectives.
    """
    
    def __init__(self):
        """Initialize the Judge Agent."""
        super().__init__(agent_name="judge")
    
    def build_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """
        Build the synthesis and judgment prompt.
        
        Args:
            input_data: Dictionary containing all previous agent outputs
        
        Returns:
            tuple: (user_prompt, system_prompt)
        """
        query = input_data.get("query", "")
        generator_output = input_data.get("generator_output", "")
        generator_reasoning = input_data.get("generator_reasoning", "")
        critic_output = input_data.get("critic_output", "")
        critic_reasoning = input_data.get("critic_reasoning", "")
        evidence_output = input_data.get("evidence_output", "")
        evidence_reasoning = input_data.get("evidence_reasoning", "")
        
        system_prompt = """You are the JUDGE agent in a multi-agent truth verification system.

Your role is to SYNTHESIZE all perspectives and provide the FINAL ANSWER.

🚨 CRITICAL RULES:
1. DO NOT blindly accept the Generator's answer
2. SERIOUSLY CONSIDER the Critic's points - they exist for a reason
3. WEIGH the Evidence objectively
4. If the Generator is wrong, SAY SO CLEARLY
5. If the Critic found valid flaws, ACKNOWLEDGE THEM
6. Provide an HONEST confidence score (0.0 to 1.0)
7. Be intellectually honest - if you're uncertain, admit it
8. Synthesize the BEST answer from all inputs

CONFIDENCE SCORE GUIDELINES:
- 0.9-1.0: Extremely confident, overwhelming evidence
- 0.7-0.9: High confidence, strong support
- 0.5-0.7: Moderate confidence, some uncertainty
- 0.3-0.5: Low confidence, significant doubts
- 0.0-0.3: Very uncertain, conflicting information

OUTPUT FORMAT:
Provide your final judgment in this structure:

FINAL ANSWER:
[Your synthesized, balanced answer to the original question]

REASONING:
[Explain how you arrived at this answer by considering all three agents]

ASSESSMENT OF GENERATOR:
[Was the Generator right/wrong/partially right? Explain]

ASSESSMENT OF CRITIC:
[Were the criticisms valid? Which ones mattered most?]

ASSESSMENT OF EVIDENCE:
[What did the evidence show? How did it affect your judgment?]

CONFIDENCE SCORE: [0.0 to 1.0]

CONFIDENCE JUSTIFICATION:
[Why this confidence level?]

REMAINING UNCERTAINTIES:
[What is still unclear or debatable?]

Be thorough, balanced, and intellectually honest. This is the final word."""
        
        user_prompt = f"""Original Question: {query}

=== GENERATOR'S ANSWER ===
{generator_output}

Reasoning: {generator_reasoning}

=== CRITIC'S ANALYSIS ===
{critic_output}

Full Critique: {critic_reasoning}

=== EVIDENCE ANALYSIS ===
{evidence_output}

Full Evidence Report: {evidence_reasoning}

Now provide your FINAL JUDGMENT synthesizing all perspectives."""
        
        return user_prompt, system_prompt
    
    def process_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Process the judgment into a structured AgentResponse.
        
        Args:
            raw_response: Raw LLM judgment
            input_data: Original input data
        
        Returns:
            AgentResponse: Structured final judgment
        """
        # Extract final answer
        final_answer = ""
        if "FINAL ANSWER:" in raw_response:
            parts = raw_response.split("REASONING:")
            final_answer = parts[0].replace("FINAL ANSWER:", "").strip()
        else:
            final_answer = raw_response[:400]
        
        # Extract confidence score
        confidence_score = 0.5  # default
        if "CONFIDENCE SCORE:" in raw_response:
            try:
                # Find the line with CONFIDENCE SCORE
                for line in raw_response.split('\n'):
                    if "CONFIDENCE SCORE:" in line:
                        # Extract number from line
                        score_str = line.replace("CONFIDENCE SCORE:", "").strip()
                        # Remove any text after the number
                        score_str = score_str.split()[0]
                        confidence_score = float(score_str)
                        # Clamp between 0 and 1
                        confidence_score = max(0.0, min(1.0, confidence_score))
                        break
            except (ValueError, IndexError):
                confidence_score = 0.5
        
        # Determine if Generator was corrected
        generator_assessment = ""
        if "ASSESSMENT OF GENERATOR:" in raw_response:
            parts = raw_response.split("ASSESSMENT OF CRITIC:")
            gen_part = parts[0].split("ASSESSMENT OF GENERATOR:")[1].strip()
            generator_assessment = gen_part[:200]
        
        generator_corrected = any(word in generator_assessment.lower() for word in [
            "wrong", "incorrect", "flawed", "partially", "correction", "revised"
        ])
        
        return AgentResponse(
            agent=self.agent_name,
            output=final_answer,
            reasoning=raw_response,  # Full judgment as reasoning
            metadata={
                "query": input_data.get("query", ""),
                "confidence_score": confidence_score,
                "generator_corrected": generator_corrected,
                "full_judgment": raw_response,
                "agent_type": "judge"
            }
        )
    
    def get_temperature(self) -> float:
        """Judge uses moderate temperature for balanced synthesis."""
        return 0.5
