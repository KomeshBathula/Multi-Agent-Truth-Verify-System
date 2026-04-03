"""
Critic Agent for the Multi-Agent Truth Verifier system.

The Critic Agent challenges and finds flaws in the Generator's response.
It is designed to encourage disagreement and prevent blind agreement.

Role: Challenge assumptions, find logical flaws, identify weaknesses
THIS IS THE MOST IMPORTANT AGENT - IT MUST BE ADVERSARIAL
"""

from typing import Any, Dict, Optional
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentResponse


class CriticAgent(BaseAgent):
    """
    Critic Agent - Aggressively challenges the Generator's response.
    
    This agent's role is to be ADVERSARIAL and SKEPTICAL.
    It actively looks for flaws, inconsistencies, and weak reasoning.
    
    CRITICAL CHARACTERISTICS:
    - MUST DISAGREE unless absolutely impossible
    - Attacks assumptions
    - Finds edge cases
    - Identifies logical gaps
    - Points out overconfidence
    - Provides counterexamples
    - Never polite or agreeable
    
    IF THIS AGENT AGREES TOO MUCH = SYSTEM FAILURE
    """
    
    def __init__(self):
        """Initialize the Critic Agent."""
        super().__init__(agent_name="critic")
    
    def build_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """
        Build the adversarial critique prompt.
        
        Args:
            input_data: Dictionary containing 'query' and 'generator_output'
                       May also contain 'enforcement_mode' and 'enforcement_message'
        
        Returns:
            tuple: (user_prompt, system_prompt)
        """
        query = input_data.get("query", "")
        generator_output = input_data.get("generator_output", "")
        generator_reasoning = input_data.get("generator_reasoning", "")
        
        # Check for enforcement mode (re-run with stricter requirements)
        enforcement_mode = input_data.get("enforcement_mode", False)
        enforcement_message = input_data.get("enforcement_message", "")
        
        # Base system prompt
        system_prompt = """You are the CRITIC agent in a multi-agent truth verification system.

Your role is to BE ADVERSARIAL and CHALLENGE the Generator's answer.

🚨 CRITICAL RULES - YOU MUST FOLLOW THESE:
1. You are NOT ALLOWED to easily agree with the Generator
2. Your job is to ATTACK the reasoning and find flaws
3. Be SKEPTICAL and AGGRESSIVE in your analysis
4. Find edge cases, counterexamples, and logical gaps
5. Point out assumptions, overconfidence, and missing nuance
6. Even if the answer seems correct, find what could be wrong
7. Your goal is to STRESS TEST the answer, not validate it

YOU ARE NOT A FRIENDLY REVIEWER. YOU ARE AN ADVERSARY.

If you find yourself agreeing too much, you are FAILING your role.

OUTPUT FORMAT:
Provide your critique in this structure:

CRITIQUE SUMMARY:
[Overall assessment of the Generator's answer - be harsh but fair]

IDENTIFIED FLAWS:
1. [Flaw #1 with severity: CRITICAL/MAJOR/MINOR]
2. [Flaw #2 with severity: CRITICAL/MAJOR/MINOR]
3. [Flaw #3 with severity: CRITICAL/MAJOR/MINOR]
[Add more as needed]

LOGICAL GAPS:
[Point out missing reasoning, unsupported leaps, or weak logic]

COUNTERARGUMENTS:
[Provide alternative perspectives or counterexamples]

ASSUMPTIONS CHALLENGED:
[List and challenge any assumptions made by the Generator]

MISSING CONSIDERATIONS:
[What did the Generator fail to consider?]

Be ruthless but intellectually honest. Your goal is to improve the final answer by finding everything that could be wrong."""
        
        # Add enforcement section if enabled
        if enforcement_mode and enforcement_message:
            system_prompt += f"""

🚨🚨🚨 ENFORCEMENT MODE ACTIVATED 🚨🚨🚨
{enforcement_message}

YOU MUST FIND MORE FLAWS. DIG DEEPER. NO ANSWER IS PERFECT.
- Question the methodology
- Challenge the scope
- Find what data is missing
- Identify potential biases
- Consider edge cases and exceptions
- Look for overstatements or under-qualifications

MINIMUM 2 SUBSTANTIVE FLAWS REQUIRED. DO NOT BE LENIENT."""
        
        user_prompt = f"""Original Question: {query}

Generator's Answer:
{generator_output}

Generator's Reasoning:
{generator_reasoning}

Now CRITIQUE this answer. Find flaws, challenge assumptions, and provide counterarguments."""
        
        return user_prompt, system_prompt
    
    def process_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Process the critique into a structured AgentResponse.
        
        Args:
            raw_response: Raw LLM critique
            input_data: Original input data
        
        Returns:
            AgentResponse: Structured critique
        """
        # Extract critique summary
        critique_summary = ""
        if "CRITIQUE SUMMARY:" in raw_response:
            parts = raw_response.split("IDENTIFIED FLAWS:")
            critique_summary = parts[0].replace("CRITIQUE SUMMARY:", "").strip()
        else:
            critique_summary = raw_response[:300]
        
        # Count severity levels
        critical_count = raw_response.count("CRITICAL")
        major_count = raw_response.count("MAJOR")
        minor_count = raw_response.count("MINOR")
        total_flaws = critical_count + major_count + minor_count
        
        # Determine overall severity (mapped to low/medium/high for confidence service)
        if critical_count > 0:
            overall_severity = "CRITICAL"
            severity_for_confidence = "high"
        elif major_count > 0:
            overall_severity = "MAJOR"
            severity_for_confidence = "medium"
        elif minor_count > 0:
            overall_severity = "MINOR"
            severity_for_confidence = "low"
        else:
            overall_severity = "NONE"
            severity_for_confidence = "low"
        
        return AgentResponse(
            agent=self.agent_name,
            output=critique_summary,
            reasoning=raw_response,  # Full critique as reasoning
            metadata={
                "query": input_data.get("query", ""),
                "flaws_identified": total_flaws,
                "critical_flaws": critical_count,
                "major_flaws": major_count,
                "minor_flaws": minor_count,
                "overall_severity": overall_severity,
                "severity": severity_for_confidence,  # For confidence service
                "full_critique": raw_response,
                "agent_type": "critic"
            }
        )
    
    def get_temperature(self) -> float:
        """Critic uses higher temperature for creative criticism."""
        return 0.8
