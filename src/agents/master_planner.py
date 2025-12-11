"""
Master Planning Agent (MPA) for Deep Research Agent

The central nervous system of the DRA. Responsible for:
- Adaptive query decomposition
- Strategic delegation to Specialized Search Agents
- Synthesis of findings into coherent reports
- Context steering for long-horizon tasks
"""

import json
import os
from typing import Dict, Any, List, Optional
from .base import BaseAgent, AgentResult


def load_prompt(prompt_name: str) -> str:
    """Load a system prompt from the prompts directory."""
    prompts_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'prompts')
    prompt_path = os.path.join(prompts_dir, f'{prompt_name}.txt')
    try:
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return f"System prompt not found: {prompt_path}"


class MasterPlannerAgent(BaseAgent):
    """
    Master Planning Agent - Orchestrates the entire research process.
    
    Takes a user query and:
    1. Decomposes it into sub-queries for parallel execution
    2. Delegates to specialized search agents
    3. Synthesizes results into a final report
    4. Steers context based on reflexion feedback
    """
    
    def __init__(self, llm_client, context_manager=None):
        super().__init__(llm_client, context_manager)
        self._system_prompt = None
    
    @property
    def system_prompt(self) -> str:
        """Lazy load system prompt from file."""
        if self._system_prompt is None:
            self._system_prompt = load_prompt('master_planner_prompt')
        return self._system_prompt

    def get_system_prompt(self) -> str:
        return self.system_prompt
    
    def decompose_query(self, query: str) -> Dict[str, Any]:
        """
        Decompose a complex query into sub-queries for parallel search.
        
        Args:
            query: The main research query
            
        Returns:
            Dictionary with sub-queries and agent assignments
        """
        decomposition_prompt = f"""Decompose the following research query into sub-queries for parallel search.

QUERY: {query}

Respond with a JSON object in this exact format:
{{
    "main_query": "the original query",
    "research_type": "general|academic|technical|mixed",
    "sub_queries": [
        {{
            "query": "specific sub-query 1",
            "agent": "web_search|academic|technical",
            "priority": 1,
            "rationale": "why this sub-query is needed"
        }},
        ...
    ],
    "synthesis_strategy": "how to combine the results",
    "expected_output_format": "what the final answer should look like"
}}

Generate 3-5 sub-queries that together comprehensively answer the main query.
"""
        
        response = self.llm.chat(
            messages=[{"role": "user", "content": decomposition_prompt}],
            system_prompt=self.SYSTEM_PROMPT,
            temperature=0.3,  # Lower temperature for structured output
        )
        
        try:
            # Extract JSON from response
            content = response.content
            # Try to find JSON in the response
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            result = json.loads(content.strip())
            
            # Store sub-queries in context if available
            if self.context and self.context.current_session_id:
                session = self.context.get_session()
                session.sub_queries = [sq["query"] for sq in result.get("sub_queries", [])]
            
            return result
            
        except json.JSONDecodeError as e:
            self.log(f"Failed to parse decomposition JSON: {e}")
            # Return a simple fallback structure
            return {
                "main_query": query,
                "research_type": "general",
                "sub_queries": [
                    {"query": query, "agent": "web_search", "priority": 1, "rationale": "Direct search"}
                ],
                "synthesis_strategy": "direct",
                "raw_response": response.content,
            }
    
    def synthesize_findings(
        self,
        query: str,
        findings: List[Dict[str, Any]],
        format_type: str = "markdown",
    ) -> str:
        """
        Synthesize findings from multiple agents into a coherent report.
        
        Args:
            query: The original research query
            findings: List of findings from search agents
            format_type: Output format (markdown, json, plain)
            
        Returns:
            Synthesized report string
        """
        findings_text = ""
        for i, finding in enumerate(findings, 1):
            score = finding.get("reliability_score", "N/A")
            score_str = f"{score:.2f}" if isinstance(score, float) else str(score)
            findings_text += f"""
### Source {i}
- **Agent**: {finding.get('agent', 'Unknown')}
- **Source**: {finding.get('source', 'Unknown')}
- **Reliability**: {score_str}
- **Content**: {finding.get('content', 'No content')}
"""
        
        synthesis_prompt = f"""Based on the following research findings, create a comprehensive synthesis that answers the original query.

ORIGINAL QUERY: {query}

FINDINGS:
{findings_text}

Create a well-structured {format_type} report that:
1. Directly answers the main query
2. Synthesizes information from multiple sources
3. Cites sources clearly with reliability indicators
4. Highlights any gaps or limitations in the research
5. Provides a confidence assessment

Format the output as clean {format_type}.
"""
        
        response = self.llm.chat(
            messages=[{"role": "user", "content": synthesis_prompt}],
            system_prompt=self.SYSTEM_PROMPT,
            temperature=0.5,
        )
        
        return response.content
    
    def identify_gaps(
        self,
        query: str,
        current_findings: List[Dict[str, Any]],
    ) -> List[str]:
        """
        Identify knowledge gaps in the current research findings.
        
        Args:
            query: The original research query
            current_findings: Current findings to evaluate
            
        Returns:
            List of identified knowledge gaps
        """
        findings_summary = "\n".join([
            f"- {f.get('content', 'No content')[:200]}..." 
            for f in current_findings[:5]
        ])
        
        gap_prompt = f"""Analyze the following research findings and identify any knowledge gaps or missing information needed to fully answer the query.

QUERY: {query}

CURRENT FINDINGS SUMMARY:
{findings_summary}

Identify specific knowledge gaps. Respond with a JSON array of gaps:
["gap 1 description", "gap 2 description", ...]

Only include actual gaps. If the research is comprehensive, respond with an empty array: []
"""
        
        response = self.llm.chat(
            messages=[{"role": "user", "content": gap_prompt}],
            system_prompt=self.SYSTEM_PROMPT,
            temperature=0.3,
        )
        
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            gaps = json.loads(content.strip())
            
            # Store in context if available
            if self.context and self.context.current_session_id:
                for gap in gaps:
                    self.context.add_knowledge_gap(gap)
            
            return gaps
            
        except json.JSONDecodeError:
            return []
    
    def execute(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Execute the master planning agent.
        
        Args:
            input_data: Must contain 'query' key, optionally 'action' key
            
        Returns:
            AgentResult with planning/synthesis results
        """
        query = input_data.get("query")
        if not query:
            return AgentResult(
                success=False,
                content=None,
                agent_name=self.name,
                error="No query provided",
            )
        
        action = input_data.get("action", "decompose")
        
        try:
            if action == "decompose":
                # Create session if context manager available
                if self.context:
                    self.context.create_session(query)
                
                result = self.decompose_query(query)
                return AgentResult(
                    success=True,
                    content=result,
                    agent_name=self.name,
                    metadata={"action": "decompose"},
                )
            
            elif action == "synthesize":
                findings = input_data.get("findings", [])
                result = self.synthesize_findings(query, findings)
                return AgentResult(
                    success=True,
                    content=result,
                    agent_name=self.name,
                    metadata={"action": "synthesize"},
                )
            
            elif action == "identify_gaps":
                findings = input_data.get("findings", [])
                result = self.identify_gaps(query, findings)
                return AgentResult(
                    success=True,
                    content=result,
                    agent_name=self.name,
                    metadata={"action": "identify_gaps"},
                )
            
            else:
                return AgentResult(
                    success=False,
                    content=None,
                    agent_name=self.name,
                    error=f"Unknown action: {action}",
                )
        
        except Exception as e:
            return AgentResult(
                success=False,
                content=None,
                agent_name=self.name,
                error=str(e),
            )
