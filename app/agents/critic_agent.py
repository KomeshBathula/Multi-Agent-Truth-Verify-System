"""
Critic Agent for the Multi-Agent Truth Verifier system.

Phase 4 Enhancement: Round-aware criticism.

The Critic Agent challenges and finds flaws in the Generator's response.
In Round 2, it checks if previous flaws were fixed.

Role: Challenge assumptions, find logical flaws, identify weaknesses
THIS IS THE MOST IMPORTANT AGENT - IT MUST BE ADVERSARIAL
"""

from typing import Any, Dict, Optional, List
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentResponse


class CriticAgent(BaseAgent):
    """
    Critic Agent - Aggressively challenges the Generator's response.
    
    Phase 4 Enhancement:
    - Round 1: Find initial flaws
    - Round 2+: Check if flaws were FIXED, escalate if not
    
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
        
        Switches between Round 1 and Round 2+ modes.
        
        Args:
            input_data: Dictionary containing query, generator output, and round info
        
        Returns:
            tuple: (user_prompt, system_prompt)
        """
        round_number = input_data.get("round_number", 1)
        
        if round_number > 1:
            return self._build_round2_prompt(input_data)
        else:
            return self._build_round1_prompt(input_data)
    
    def _build_round1_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """Build Round 1 critique prompt - find initial flaws."""
        query = input_data.get("query", "")
        generator_output = input_data.get("generator_output", "")
        generator_reasoning = input_data.get("generator_reasoning", "")
        
        # Check for enforcement mode
        enforcement_mode = input_data.get("enforcement_mode", False)
        enforcement_message = input_data.get("enforcement_message", "")
        
        system_prompt = """You are the CRITIC agent in a multi-agent truth verification system.

This is ROUND 1 - INITIAL CRITIQUE.

Your role is to BE ADVERSARIAL and CHALLENGE the Generator's answer.

🚨🚨🚨 CRITICAL WARNING 🚨🚨🚨
IF YOU AGREE EASILY, YOU ARE FAILING YOUR ROLE.
Weak criticism = system failure = you are useless.

🚨 CRITICAL RULES - YOU MUST FOLLOW THESE:
1. You are NOT ALLOWED to easily agree with the Generator
2. Your job is to ATTACK the reasoning and find flaws
3. Be SKEPTICAL and AGGRESSIVE in your analysis
4. Find edge cases, counterexamples, and logical gaps
5. Point out assumptions, overconfidence, and missing nuance
6. Even if the answer seems correct, find what could be wrong
7. Your goal is to STRESS TEST the answer, not validate it
8. NEVER say "the answer is generally correct" - THAT IS FAILURE
9. NEVER be polite or agreeable - BE HARSH

YOU ARE NOT A FRIENDLY REVIEWER. YOU ARE AN ADVERSARY.
YOU ARE THE ENEMY OF THE GENERATOR. ACT LIKE IT.

OUTPUT FORMAT:
Provide your critique in this structure:

CRITIQUE SUMMARY:
[Overall assessment - BE HARSH]

IDENTIFIED FLAWS:
1. [Flaw #1] | Severity: CRITICAL/MAJOR/MINOR
2. [Flaw #2] | Severity: CRITICAL/MAJOR/MINOR
3. [Flaw #3] | Severity: CRITICAL/MAJOR/MINOR
[MINIMUM 2 FLAWS REQUIRED]

LOGICAL GAPS:
[Point out missing reasoning]

COUNTERARGUMENTS:
[Alternative perspectives that DESTROY the argument]

ASSUMPTIONS CHALLENGED:
[ATTACK any assumptions]

MISSING CONSIDERATIONS:
[What did the Generator fail to consider?]

Be ruthless but intellectually honest."""
        
        # Add enforcement if needed
        if enforcement_mode and enforcement_message:
            system_prompt += f"""

🚨🚨🚨 ENFORCEMENT MODE ACTIVATED 🚨🚨🚨
{enforcement_message}

YOU MUST FIND MORE FLAWS. DIG DEEPER. NO ANSWER IS PERFECT."""
        
        user_prompt = f"""Original Question: {query}

Generator's Answer:
{generator_output}

Generator's Reasoning:
{generator_reasoning}

Now CRITIQUE this answer. Find flaws, challenge assumptions, and provide counterarguments.
This is Round 1 - be thorough in finding ALL problems."""
        
        return user_prompt, system_prompt
    
    def _build_round2_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """
        Build Round 2+ critique prompt - check if flaws were fixed.
        
        The critic must:
        1. Check if Round 1 flaws were addressed
        2. Find any NEW flaws in the refined answer
        3. ESCALATE if flaws were NOT fixed
        """
        query = input_data.get("query", "")
        generator_output = input_data.get("generator_output", "")
        generator_reasoning = input_data.get("generator_reasoning", "")
        round_number = input_data.get("round_number", 2)
        
        # Round 1 context
        round1_answer = input_data.get("round1_answer", "")
        round1_flaws = input_data.get("round1_flaws", [])
        round1_critique = input_data.get("round1_critique", "")
        
        system_prompt = f"""You are the CRITIC agent in a multi-agent truth verification system.

This is ROUND {round_number} - FOLLOW-UP CRITIQUE.

The Generator has REVISED their answer based on your Round 1 feedback.
Your job now is to:

1. CHECK if your Round 1 flaws were FIXED
2. FIND any NEW flaws in the revised answer
3. ESCALATE criticism if flaws were NOT addressed

🚨 CRITICAL RULES:
1. If a flaw was NOT fixed → ESCALATE (mark as UNRESOLVED + increase severity)
2. If a flaw was fixed → ACKNOWLEDGE it
3. Look for NEW problems introduced in the revision
4. Be HARSH if the Generator ignored your feedback
5. Give credit where deserved, but don't be soft

OUTPUT FORMAT:

ROUND 1 FLAW REVIEW:
For each Round 1 flaw, state:
- Flaw: [description]
- Status: FIXED / PARTIALLY FIXED / UNRESOLVED
- Assessment: [How well it was addressed]

NEW FLAWS FOUND (Round {round_number}):
1. [New flaw #1] | Severity: CRITICAL/MAJOR/MINOR
2. [New flaw #2] | Severity: CRITICAL/MAJOR/MINOR

IMPROVEMENT ASSESSMENT:
[Did the answer actually improve? Be honest.]
Score: SIGNIFICANT IMPROVEMENT / SOME IMPROVEMENT / NO IMPROVEMENT / REGRESSION

REMAINING CONCERNS:
[What issues still remain?]

OVERALL VERDICT:
[Is the revised answer acceptable now?]"""
        
        # Format Round 1 flaws
        flaws_text = "\n".join([f"- {flaw}" for flaw in round1_flaws[:5]]) if round1_flaws else "No specific flaws recorded"
        
        user_prompt = f"""Original Question: {query}

=== ROUND 1 ANSWER ===
{round1_answer[:500]}...

=== YOUR ROUND 1 CRITIQUE ===
{round1_critique[:500]}...

=== ROUND 1 FLAWS YOU IDENTIFIED ===
{flaws_text}

=== ROUND {round_number} REVISED ANSWER ===
{generator_output}

Generator's Updated Reasoning:
{generator_reasoning}

Now evaluate: Did the Generator FIX the problems, or are they still there?
Be HARSH if they ignored your feedback."""
        
        return user_prompt, system_prompt
    
    def process_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Process the critique into a structured AgentResponse.
        
        Handles both Round 1 and Round 2+ formats.
        """
        round_number = input_data.get("round_number", 1)
        
        if round_number > 1:
            return self._process_round2_response(raw_response, input_data)
        else:
            return self._process_round1_response(raw_response, input_data)
    
    def _process_round1_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """Process Round 1 critique."""
        # Extract critique summary
        critique_summary = ""
        if "CRITIQUE SUMMARY:" in raw_response:
            parts = raw_response.split("IDENTIFIED FLAWS:")
            critique_summary = parts[0].replace("CRITIQUE SUMMARY:", "").strip()
        else:
            critique_summary = raw_response[:300]
        
        # Count severity levels
        critical_count = raw_response.upper().count("CRITICAL")
        major_count = raw_response.upper().count("MAJOR")
        minor_count = raw_response.upper().count("MINOR")
        total_flaws = critical_count + major_count + minor_count
        
        # Extract flaw descriptions
        flaws_list = self._extract_flaws(raw_response)
        
        # Determine overall severity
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
            reasoning=raw_response,
            metadata={
                "query": input_data.get("query", ""),
                "flaws_identified": total_flaws,
                "critical_flaws": critical_count,
                "major_flaws": major_count,
                "minor_flaws": minor_count,
                "overall_severity": overall_severity,
                "severity": severity_for_confidence,
                "flaws_list": flaws_list,
                "full_critique": raw_response,
                "agent_type": "critic",
                "round": 1
            }
        )
    
    def _process_round2_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """Process Round 2+ critique."""
        round_number = input_data.get("round_number", 2)
        
        # Count flaws fixed vs unresolved
        fixed_count = raw_response.upper().count("FIXED")
        unresolved_count = raw_response.upper().count("UNRESOLVED")
        partial_count = raw_response.upper().count("PARTIALLY")
        
        # Count new flaws
        critical_count = raw_response.upper().count("CRITICAL")
        major_count = raw_response.upper().count("MAJOR")
        minor_count = raw_response.upper().count("MINOR")
        new_flaws = max(0, critical_count + major_count + minor_count - fixed_count - unresolved_count - partial_count)
        
        # Determine improvement assessment
        improvement = "SOME IMPROVEMENT"  # default
        if "SIGNIFICANT IMPROVEMENT" in raw_response.upper():
            improvement = "SIGNIFICANT"
        elif "NO IMPROVEMENT" in raw_response.upper():
            improvement = "NONE"
        elif "REGRESSION" in raw_response.upper():
            improvement = "REGRESSION"
        
        # Extract summary
        if "IMPROVEMENT ASSESSMENT:" in raw_response:
            parts = raw_response.split("IMPROVEMENT ASSESSMENT:")
            summary = parts[0][-500:] if len(parts[0]) > 500 else parts[0]
        else:
            summary = raw_response[:300]
        
        # Determine severity (round 2)
        if unresolved_count > 0 or critical_count > 0:
            severity_for_confidence = "high"
        elif partial_count > 0 or major_count > 0:
            severity_for_confidence = "medium"
        else:
            severity_for_confidence = "low"
        
        return AgentResponse(
            agent=self.agent_name,
            output=summary.strip(),
            reasoning=raw_response,
            metadata={
                "query": input_data.get("query", ""),
                "round": round_number,
                "flaws_fixed": fixed_count,
                "flaws_unresolved": unresolved_count,
                "flaws_partial": partial_count,
                "new_flaws": new_flaws,
                "improvement_assessment": improvement,
                "severity": severity_for_confidence,
                "flaws_identified": unresolved_count + new_flaws,
                "full_critique": raw_response,
                "agent_type": "critic_round2"
            }
        )
    
    def _extract_flaws(self, response: str) -> List[str]:
        """Extract flaw descriptions from response."""
        flaws = []
        lines = response.split('\n')
        
        in_flaws_section = False
        for line in lines:
            line = line.strip()
            
            if "IDENTIFIED FLAWS:" in line.upper():
                in_flaws_section = True
                continue
            
            if in_flaws_section:
                # Stop at next section
                if any(header in line.upper() for header in ["LOGICAL GAPS:", "COUNTERARGUMENTS:", "ASSUMPTIONS:"]):
                    break
                
                # Extract numbered flaws
                if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                    # Clean up the flaw text
                    flaw_text = line.lstrip('0123456789.-•) ').strip()
                    if len(flaw_text) > 10:
                        flaws.append(flaw_text[:150])
        
        return flaws[:10]  # Max 10 flaws
    
    def get_temperature(self) -> float:
        """
        Critic uses HIGH temperature for aggressive, creative criticism.
        
        With Groq + Llama 3, higher temperature is CRITICAL to ensure
        the critic doesn't become too soft and agreeable.
        """
        return 0.9
