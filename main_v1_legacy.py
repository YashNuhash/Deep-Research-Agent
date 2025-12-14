"""
Deep Research Agent - Main Orchestrator

Orchestrates the multi-agent research workflow:
1. Query decomposition via Master Planning Agent
2. Parallel search via Specialized Search Agents
3. Validation via Source Validation Agent
4. Self-correction via Reflexion loop
5. Report synthesis
"""

import os
import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime

from dotenv import load_dotenv

from src.core.llm_client import LLMClient
from src.core.context_manager import ContextManager
from src.agents.master_planner import MasterPlannerAgent
from src.agents.web_search import WebSearchAgent
from src.agents.source_validator import SourceValidatorAgent
from src.agents.reflexion import ReflexionAgent

load_dotenv()


@dataclass
class ResearchResult:
    """Final research result"""
    query: str
    report: str
    sources: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    iterations: int
    created_at: str


class DeepResearchOrchestrator:
    """
    Main orchestrator for the Deep Research Agent system.
    
    Coordinates all agents through the research workflow:
    Query → Decompose → Search (parallel) → Validate → Reflect → Synthesize
    """
    
    def __init__(
        self,
        search_provider: str = "exa",
        max_iterations: int = 3,
        verbose: bool = True,
    ):
        """
        Initialize the orchestrator.
        
        Args:
            search_provider: Search API to use (exa, tavily)
            max_iterations: Maximum reflexion iterations
            verbose: Enable verbose logging
        """
        self.verbose = verbose
        self.max_iterations = max_iterations
        
        # Initialize core components
        self.llm = LLMClient()
        self.context = ContextManager()
        
        # Initialize agents
        self.master_planner = MasterPlannerAgent(self.llm, self.context)
        self.web_search = WebSearchAgent(self.llm, self.context, search_provider)
        self.validator = SourceValidatorAgent(self.llm, self.context)
        self.reflexion = ReflexionAgent(self.llm, self.context)
    
    def log(self, message: str) -> None:
        """Log message if verbose mode is enabled."""
        if self.verbose:
            print(f"[Orchestrator] {message}")
    
    def research(self, query: str) -> ResearchResult:
        """
        Execute a full research workflow.
        
        Args:
            query: The research query to investigate
            
        Returns:
            ResearchResult with final report and metadata
        """
        self.log(f"Starting research: {query}")
        start_time = datetime.now()
        
        # Create research session
        session_id = self.context.create_session(query)
        self.log(f"Session created: {session_id}")
        
        # Phase 1: Query Decomposition
        self.log("Phase 1: Decomposing query...")
        decomposition_result = self.master_planner.execute({
            "query": query,
            "action": "decompose",
        })
        
        if not decomposition_result.success:
            return self._error_result(query, f"Decomposition failed: {decomposition_result.error}")
        
        decomposition = decomposition_result.content
        sub_queries = [sq["query"] for sq in decomposition.get("sub_queries", [])]
        self.log(f"Generated {len(sub_queries)} sub-queries")
        
        # Initialize findings collection
        all_findings = []
        executed_queries = [query] + sub_queries
        iteration = 0
        
        # Main research loop with reflexion
        while iteration < self.max_iterations:
            self.log(f"\n--- Iteration {iteration + 1} ---")
            
            # Phase 2: Parallel Search
            self.log("Phase 2: Executing searches...")
            queries_to_search = sub_queries if iteration == 0 else executed_queries[-3:]
            
            for sq in queries_to_search:
                self.log(f"  Searching: {sq[:50]}...")
                search_result = self.web_search.execute({
                    "query": sq,
                    "num_results": 3,
                })
                
                if search_result.success:
                    all_findings.extend(search_result.content)
            
            self.log(f"Total findings: {len(all_findings)}")
            
            # Phase 3: Validation
            self.log("Phase 3: Validating sources...")
            validation_result = self.validator.execute({
                "findings": all_findings,
            })
            
            if validation_result.success:
                all_findings = validation_result.content
                self.log(f"Validation complete. Avg reliability: {validation_result.metadata.get('avg_reliability')}")
            
            # Phase 4: Reflexion
            self.log("Phase 4: Reflexion critique...")
            reflexion_result = self.reflexion.execute({
                "query": query,
                "findings": all_findings,
                "iteration": iteration,
                "previous_queries": executed_queries,
            })
            
            if reflexion_result.success:
                critique = reflexion_result.content
                should_continue = reflexion_result.metadata.get("continue_research", False)
                quality = reflexion_result.metadata.get("quality_score", 0)
                
                self.log(f"Quality: {quality}, Continue: {should_continue}")
                
                if not should_continue:
                    self.log("Reflexion indicates research complete")
                    break
                
                # Get refined queries for next iteration
                refined = critique.get("refined_queries", [])
                if refined:
                    executed_queries.extend(refined)
                    sub_queries = refined
            
            iteration += 1
        
        # Phase 5: Final Synthesis
        self.log("\nPhase 5: Synthesizing final report...")
        
        # Get validated findings only
        validated_findings = [
            f for f in all_findings
            if (f.get("reliability_score") or 0) >= 0.5
        ]
        
        synthesis_result = self.master_planner.execute({
            "query": query,
            "action": "synthesize",
            "findings": validated_findings,
        })
        
        if not synthesis_result.success:
            report = "Unable to synthesize findings."
        else:
            report = synthesis_result.content
        
        # Compile final result
        duration = (datetime.now() - start_time).total_seconds()
        
        result = ResearchResult(
            query=query,
            report=report,
            sources=[
                {
                    "url": f.get("source"),
                    "reliability": f.get("reliability_score"),
                    "agent": f.get("agent"),
                }
                for f in validated_findings[:20]
            ],
            metadata={
                "session_id": session_id,
                "duration_seconds": round(duration, 2),
                "total_findings": len(all_findings),
                "validated_findings": len(validated_findings),
                "total_queries": len(executed_queries),
                "tokens_used": self.llm.get_usage_stats()["total_tokens"],
            },
            iterations=iteration + 1,
            created_at=datetime.now().isoformat(),
        )
        
        self.log(f"\nResearch complete in {duration:.1f}s")
        return result
    
    def _error_result(self, query: str, error: str) -> ResearchResult:
        """Generate an error result."""
        return ResearchResult(
            query=query,
            report=f"Research failed: {error}",
            sources=[],
            metadata={"error": error},
            iterations=0,
            created_at=datetime.now().isoformat(),
        )
    
    def save_result(self, result: ResearchResult, filepath: str) -> None:
        """Save research result to a file."""
        data = {
            "query": result.query,
            "report": result.report,
            "sources": result.sources,
            "metadata": result.metadata,
            "iterations": result.iterations,
            "created_at": result.created_at,
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)


def main():
    """Run a sample research query."""
    import sys
    
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else \
        "What are the latest advancements in AI agent architectures in 2024?"
    
    print("=" * 60)
    print("Deep Research Agent")
    print("=" * 60)
    print(f"\nQuery: {query}\n")
    
    try:
        orchestrator = DeepResearchOrchestrator(
            search_provider="exa",
            max_iterations=3,
            verbose=True,
        )
        
        result = orchestrator.research(query)
        
        print("\n" + "=" * 60)
        print("RESEARCH REPORT")
        print("=" * 60)
        print(result.report)
        print("\n" + "-" * 60)
        print(f"Sources: {len(result.sources)}")
        print(f"Iterations: {result.iterations}")
        print(f"Duration: {result.metadata.get('duration_seconds', 0)}s")
        print(f"Tokens: {result.metadata.get('tokens_used', 0)}")
        
    except Exception as e:
        print(f"\nError: {e}")
        raise


if __name__ == "__main__":
    main()
