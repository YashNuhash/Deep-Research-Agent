# Deep Research Agent: Methodology & Architecture Deep Dive

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [Core Methodology](#core-methodology)
3. [System Architecture](#system-architecture)
4. [Agent Architecture Diagram](#agent-architecture-diagram)
5. [Detailed Component Breakdown](#detailed-component-breakdown)
6. [Workflow Execution Flow](#workflow-execution-flow)
7. [Key Innovations](#key-innovations)
8. [Quality Assurance Mechanisms](#quality-assurance-mechanisms)

---

## Executive Summary

The **Deep Research Agent (DRA)** is a multi-agent orchestration system designed to perform autonomous, verifiable knowledge synthesis through a combination of intelligent query decomposition, parallel multi-source search, source validation, and iterative self-correction. Built on Kestra orchestration and powered by Together AI's Llama models, DRA represents a paradigm shift from simple information retrieval to **intelligent reasoning-driven research**.

Unlike traditional search engines or basic chatbots, DRA implements a sophisticated **agentic workflow** that mirrors how expert researchers conduct in-depth investigations: breaking down complex questions, gathering evidence from diverse sources, validating findings, and self-correcting when gaps are identified.

---

## Core Methodology

### 1. **Adaptive Query Decomposition (AQD)**

**Purpose**: Transform complex research queries into manageable, parallelizable sub-queries

**Process**:
```
Complex Query → Semantic Analysis → Sub-Query Generation → Priority Assignment
```

**Key Features**:
- **Semantic Understanding**: The Master Planner understands research intent and scope
- **Multi-Dimensional Decomposition**: Breaks queries into 3-7 focused sub-queries
- **Agent Assignment**: Routes each sub-query to optimal specialized agent (web, academic, technical)
- **Priority Ranking**: Assigns priority levels (1=critical, 3=supplementary)
- **Synthesis Strategy**: Defines how to combine results

**Example Decomposition**:
```
Input: "What are the latest advancements in AI agent architectures?"

Output:
├── Sub-Query 1: "Recent AI agent frameworks (2024)" → Web Search
├── Sub-Query 2: "Agentic AI research papers ArXiv" → Academic Search
├── Sub-Query 3: "Open source AI agent implementations" → Technical Search
└── Sub-Query 4: "Enterprise AI agents adoption patterns" → Web Search
```

**Benefits**:
- Parallel execution (queries processed simultaneously)
- Reduced hallucination (focused queries → more specific results)
- Comprehensive coverage (different search modalities)
- Efficient context management

---

### 2. **Parallel Multi-Source Search (PMSS)**

**Purpose**: Gather evidence from diverse, high-quality sources simultaneously

**Search Modalities**:

| Search Type | Agent | API Provider | Best For |
|------------|-------|-------------|----------|
| Web Search | WebSearchAgent | Exa/Tavily | Current events, blogs, news |
| Academic Search | AcademicSearchAgent | ArXiv/Google Scholar | Research papers, citations |
| Technical Search | TechnicalSearchAgent | Firecrawl/GitHub | Code, documentation, implementations |

**Methodology**:
- **AI-Native APIs**: Uses Exa and Tavily (designed for LLM agents, not human browsing)
- **Neural Search**: Semantic ranking rather than keyword matching
- **Parallel Execution**: All sub-queries searched simultaneously (3-7 concurrent requests)
- **Structured Output**: Results normalized into standardized format

**Search Result Structure**:
```json
{
  "source": "url_or_identifier",
  "title": "content_title",
  "content": "extracted_text",
  "author": "optional_author",
  "published_date": "ISO_timestamp",
  "metadata": {
    "domain_authority": "score",
    "content_type": "article|paper|code|...",
    "length": 5000
  }
}
```

**Advantages**:
- Concurrent execution (5-10x faster than sequential)
- Source diversity prevents bias
- AI-optimized APIs return relevant content for LLMs
- Structured output enables downstream processing

---

### 3. **LLM-as-a-Judge Source Validation (LJSV)**

**Purpose**: Evaluate reliability, veracity, and quality of sources using fine-tuned reasoning

**Validation Dimensions**:

```
Finding → [Credibility Analysis] → [Veracity Assessment] → [Consistency Check] → Reliability Score (0-1)
```

**Scoring Criteria**:

| Criterion | Weight | Assessment |
|-----------|--------|------------|
| **Source Credibility** | 30% | Domain authority, publication reputation, author expertise |
| **Content Veracity** | 35% | Claim accuracy, evidence support, peer-reviewed status |
| **Recency** | 15% | Publication date relevance to query |
| **Consistency** | 20% | Cross-source agreement, conflict detection |

**Validation Process**:
1. **Extract Key Claims**: Identify factual assertions in content
2. **Evidence Assessment**: Check for supporting citations and data
3. **Bias Detection**: Identify potential conflicts of interest
4. **Source Credibility**: Evaluate domain authority and publication type
5. **Score Assignment**: Generate 0-1 reliability score with explanation

**Scoring Rules**:
- Academic papers (peer-reviewed) → 0.7-0.95
- Official documentation/Government → 0.7-0.90
- Major news outlets → 0.60-0.85
- Blogs/Forums → 0.40-0.65
- Unverified sources → 0.0-0.40

**Output**:
```json
{
  "source": "url",
  "reliability_score": 0.82,
  "source_credibility": "high",
  "content_veracity": "verified",
  "key_claims": ["claim1", "claim2"],
  "supported_claims": ["claims with evidence"],
  "unsupported_claims": [],
  "potential_issues": [],
  "validation_notes": "Peer-reviewed academic source with clear methodology",
  "recommendation": "accept"
}
```

**Why This Matters**:
- Prevents misinformation propagation
- Provides transparency on source quality
- Enables users to verify claims
- Supports decision-making with confidence scores

---

### 4. **Reflexion-Based Iterative Refinement (RIR)**

**Purpose**: Implement self-correction loop to identify gaps and improve research quality

**Inspired by**: [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366)

**Loop Structure**:
```
Research Output → Critique Generation → Gap Identification → Query Refinement → New Search → Repeat
```

**Critique Dimensions**:

```json
{
  "overall_quality": 0.75,
  "query_coverage": "partial",
  "source_diversity": "medium",
  "key_strengths": [
    "Good coverage of recent developments",
    "Multiple authoritative sources"
  ],
  "knowledge_gaps": [
    "Limited academic perspective",
    "Missing implementation details"
  ],
  "quality_issues": [
    "Some sources lack peer review",
    "Potential bias toward certain vendors"
  ],
  "continue_research": true,
  "stop_reason": null,
  "refined_queries": [
    "Academic research on agent architectures 2024",
    "Open source vs proprietary agent comparison"
  ],
  "priority_focus": "Academic depth and implementation diversity"
}
```

**Termination Conditions**:
- Quality score ≥ 0.80 (threshold)
- Query coverage = "complete"
- No new gaps identified
- Maximum iterations (3-5) reached
- Diminishing returns in findings

**Iteration Strategy**:
- **Iteration 1**: Broad search across all sources
- **Iteration 2**: Depth refinement based on gaps
- **Iteration 3**: Validation and conflict resolution
- **Final**: Report synthesis

**Benefits**:
- Automatic quality assurance
- Prevents premature conclusion
- Identifies and addresses blind spots
- Improves source diversity
- Achieves comprehensive coverage

---

### 5. **Report Synthesis & Finalization (RSF)**

**Purpose**: Transform validated findings into coherent, cited research report

**Synthesis Process**:

```
Validated Findings → Thematic Organization → Narrative Construction → Citation Integration → Final Report
```

**Report Structure**:
```markdown
# [Query Summary]

## Executive Summary
[Key findings overview]

## [Theme 1]
[Narrative with citations to validated sources]

## [Theme 2]
[Detailed exploration with evidence]

## Conclusions
[Summary of findings and implications]

## Sources & References
[Complete citation list with reliability scores]
```

**Quality Requirements**:
- Only sources with reliability_score ≥ 0.50 included
- Clear distinction between findings (from sources) and synthesis (agent reasoning)
- Citation format: [Source Title (Reliability: 0.82)](url)
- Cross-references between related findings
- Confidence indicators for different claims

---

## System Architecture

### High-Level Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interface Layer                      │
│                   (Vercel Frontend)                          │
│              Research Query Input / Results                  │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST API
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              Orchestration & Execution Layer                 │
│                 (Kestra Workflow Engine)                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │    Master Planning Agent (Query Decomposition)       │   │
│  └────────────────┬───────────────────────────────────┬─┘   │
│                   │                                   │      │
│          ┌────────┴────────┬──────────────┬───────────┴──┐   │
│          ▼                 ▼              ▼              ▼   │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│  │ Web Search   │ │  Academic    │ │ Technical    │ [ParOps]│
│  │  Agent       │ │ Search Agent │ │Search Agent  │        │
│  └──────────────┘ └──────────────┘ └──────────────┘        │
│          │                 │              │                 │
│          └────────┬────────┴──────────────┘                 │
│                   ▼                                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │   Source Validation Agent (LLM-as-Judge)            │   │
│  └────────────────┬───────────────────────────────────┬─┘   │
│                   │                                   │      │
│                   ▼                                   │      │
│  ┌──────────────────────────────────────────────────┐ │     │
│  │    Reflexion Agent (Quality Assessment)          │ │     │
│  └──────────────┬───────────────────────────────────┤ │     │
│                 │ Continue?                         │ │     │
│          ┌──────┴──────┐                            │ │     │
│          │Yes (loop)   │ No                         │ │     │
│          ▼             └──────────────┬─────────────┘ │     │
│      [More Searches]               ▼                 │     │
│                    ┌──────────────────────────────┐ │     │
│                    │Master Planner (Synthesis)    │◄┘     │
│                    │Create Final Report          │       │
│                    └──────────────┬───────────────┘       │
└─────────────────────────────────────┼──────────────────────┘
                                      │
                         ┌────────────▼─────────────┐
                         │   LLM Inference Layer    │
                         │   (Together AI)          │
                         │  Llama-3.1-70B          │
                         └──────────────────────────┘
```

---

## Agent Architecture Diagram

### Detailed Multi-Agent System Architecture

```
╔════════════════════════════════════════════════════════════════════════════╗
║              DEEP RESEARCH AGENT - MULTI-AGENT ARCHITECTURE                ║
╚════════════════════════════════════════════════════════════════════════════╝

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ USER LAYER (Vercel Frontend)                                              ┃
┃ ┌─────────────────────────────────────────────────────────────────────┐  ┃
┃ │ Research Query Input [text area]                                    │  ┃
┃ │ Status: Loading... │ Execution Progress (10/10)                    │  ┃
┃ │ Results Display [markdown rendered report with sources]           │  ┃
┃ └─────────────────────────────────────────────────────────────────────┘  ┃
┗━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                      │ HTTP POST: {"query": "user_input"}
                      ▼
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ ORCHESTRATION LAYER (Kestra + Python)                                     ┃
┃                                                                             ┃
┃ ┌─────────────────────────────────────────────────────────────────────┐  ┃
┃ │ AGENT 1: Master Planning Agent (MPA)                               │  ┃
┃ │ ┌───────────────────────────────────────────────────────────────┐  │  ┃
┃ │ │ Responsibility: Query Understanding & Orchestration          │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ Function 1: decompose_query()                                │  │  ┃
┃ │ │   Input:  Complex research query                             │  │  ┃
┃ │ │   Output: Sub-queries with agent assignments                │  │  ┃
┃ │ │   Logic:  Semantic analysis → Strategic decomposition       │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ Function 2: synthesize_report()                              │  │  ┃
┃ │ │   Input:  Validated findings + query                         │  │  ┃
┃ │ │   Output: Coherent research report                           │  │  ┃
┃ │ │   Logic:  Thematic organization → Narrative generation      │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ System Prompt: master_planner_prompt.txt                     │  │  ┃
┃ │ │ Temperature: 0.3 (lower = more consistent decomposition)     │  │  ┃
┃ │ └───────────────────────────────────────────────────────────────┘  │  ┃
┃ └─────────────────┬──────────────────────────────────────────────────┘  ┃
┃                   │ Step 1: Query Decomposition
┃                   │ Example output:
┃                   │ {
┃                   │   "main_query": "What are latest AI advancements?",
┃                   │   "research_type": "mixed",
┃                   │   "sub_queries": [
┃                   │     {"query": "AI 2024", "agent": "web_search", "priority": 1},
┃                   │     {"query": "AI papers ArXiv", "agent": "academic", "priority": 1},
┃                   │     {"query": "Open source AI agents", "agent": "technical", "priority": 2}
┃                   │   ]
┃                   │ }
┃                   ▼
┃ ┌───────────────────────────────────────────────────────────────────────┐┃
┃ │ PARALLEL EXECUTION: AGENT 2, 3, 4 (Specialized Search Agents)       ││┃
┃ │                                                                        ││┃
┃ │ ┌──────────────────────────┬──────────────────────────┬─────────────┐││┃
┃ │ │ AGENT 2: Web Search      │ AGENT 3: Academic       │ AGENT 4:    │││┃
┃ │ │ Agent (WSA)              │ Search Agent (ASA)      │ Technical   │││┃
┃ │ │                          │                         │ Search      │││┃
┃ │ │ API: Exa / Tavily        │ API: ArXiv / Scholar    │ Agent (TSA) │││┃
┃ │ │ Type: Neural Search      │ Type: API calls         │ API: Fire-  │││┃
┃ │ │ Optimized for: Current   │ Optimized for: Aca-    │ crawl/Github││┃
┃ │ │ events, blogs, news      │ demic depth, citations  │ Optimized   │││┃
┃ │ │                          │                         │ for: Code & │││┃
┃ │ │ execute():               │ execute():              │ docs        │││┃
┃ │ │  1. Call search API      │  1. API query          │            │││┃
┃ │ │  2. Extract content      │  2. Extract abstract   │ execute():  │││┃
┃ │ │  3. Normalize format     │  3. Get full text      │  1. Crawl  │││┃
┃ │ │  4. Return AgentResult   │  4. Normalize          │  2. Parse  │││┃
┃ │ │                          │  5. Return             │  3. Extract│││┃
┃ │ │ Returns: 3-5 findings    │                        │  4. Normalize││┃
┃ │ │ {source, title, content, │ Returns: 3-5 papers    │            │││┃
┃ │ │  author, published_date} │ {title, authors,       │ Returns:   │││┃
┃ │ │                          │  abstract, url}        │ Code repos,│││┃
┃ │ │ Temperature: 0.0         │                        │ docs       │││┃
┃ │ │ (deterministic result)   │ Temperature: 0.0       │ Temp: 0.0  │││┃
┃ │ └──────────────────────────┴──────────────────────────┴─────────────┘││┃
┃ │ [Parallel Execution: 3-7 concurrent API calls]                       ││┃
┃ └───────────────────────┬──────────────────────────────────────────────┘┃
┃                         │ Step 2: Gather Evidence (All sources combined)
┃                         │ Total: 9-21 findings from diverse sources
┃                         ▼
┃ ┌─────────────────────────────────────────────────────────────────────┐  ┃
┃ │ AGENT 5: Source Validation Agent (SVA)                             │  ┃
┃ │ ┌───────────────────────────────────────────────────────────────┐  │  ┃
┃ │ │ Responsibility: Quality Assurance & Fact Verification         │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ LLM-as-a-Judge Framework:                                     │  │  ┃
┃ │ │ For each finding:                                             │  │  ┃
┃ │ │   1. Extract key claims from content                         │  │  ┃
┃ │ │   2. Assess source credibility (domain, pub type)            │  │  ┃
┃ │ │   3. Verify claim support (evidence, citations)              │  │  ┃
┃ │ │   4. Check recency and relevance                             │  │  ┃
┃ │ │   5. Detect potential bias or conflicts                      │  │  ┃
┃ │ │   6. Assign reliability score (0-1)                          │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ validate_finding() output:                                   │  │  ┃
┃ │ │ {                                                              │  │  ┃
┃ │ │   "source": "url",                                            │  │  ┃
┃ │ │   "reliability_score": 0.82,                                 │  │  ┃
┃ │ │   "source_credibility": "high|medium|low",                   │  │  ┃
┃ │ │   "content_veracity": "verified|likely|uncertain|questionable",│  │  ┃
┃ │ │   "key_claims": ["claim1", "claim2"],                        │  │  ┃
┃ │ │   "supported_claims": [...],                                 │  │  ┃
┃ │ │   "unsupported_claims": [...],                               │  │  ┃
┃ │ │   "potential_issues": ["bias", "outdated"],                  │  │  ┃
┃ │ │   "validation_notes": "Peer-reviewed...",                    │  │  ┃
┃ │ │   "recommendation": "accept|verify|reject"                   │  │  ┃
┃ │ │ }                                                              │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ Scoring Criteria:                                             │  │  ┃
┃ │ │ • Source Credibility: 30% weight                              │  │  ┃
┃ │ │ • Content Veracity: 35% weight                                │  │  ┃
┃ │ │ • Recency: 15% weight                                         │  │  ┃
┃ │ │ • Cross-source Consistency: 20% weight                        │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ System Prompt: source_validator_prompt.txt                    │  │  ┃
┃ │ │ Temperature: 0.2 (very low for consistent scoring)            │  │  ┃
┃ │ └───────────────────────────────────────────────────────────────┘  │  ┃
┃ └─────────────────────────┬──────────────────────────────────────────┘  ┃
┃                           │ Step 3: Validation Complete
┃                           │ Each finding now has reliability_score
┃                           │ Filter: score >= 0.50 for continued use
┃                           ▼
┃ ┌─────────────────────────────────────────────────────────────────────┐  ┃
┃ │ AGENT 6: Reflexion Agent (RA)                                      │  ┃
┃ │ ┌───────────────────────────────────────────────────────────────┐  │  ┃
┃ │ │ Responsibility: Quality Assessment & Iterative Refinement     │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ critique() method evaluates:                                  │  │  ┃
┃ │ │   • Overall quality score (0-1)                              │  │  ┃
┃ │ │   • Query coverage (complete|partial|minimal|none)            │  │  ┃
┃ │ │   • Source diversity (high|medium|low)                        │  │  ┃
┃ │ │   • Key strengths and weaknesses                              │  │  ┃
┃ │ │   • Knowledge gaps and issues                                 │  │  ┃
┃ │ │   • Whether to continue research                              │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ Decision Tree:                                                │  │  ┃
┃ │ │ ┌────────────────────────────────────────────────────────┐   │  │  ┃
┃ │ │ │ Continue Research?                                     │   │  │  ┃
┃ │ │ ├────────────────────────────────────────────────────────┤   │  │  ┃
┃ │ │ │ If quality_score >= 0.80 & coverage == 'complete'    │   │  │  ┃
┃ │ │ │   → STOP, proceed to synthesis                       │   │  │  ┃
┃ │ │ │                                                        │   │  │  ┃
┃ │ │ │ If knowledge_gaps detected & iteration < max        │   │  │  ┃
┃ │ │ │   → Generate refined_queries, CONTINUE             │   │  │  ┃
┃ │ │ │                                                        │   │  │  ┃
┃ │ │ │ If iteration >= max_iterations (3-5)                │   │  │  ┃
┃ │ │ │   → STOP (safety limit)                             │   │  │  ┃
┃ │ │ │                                                        │   │  │  ┃
┃ │ │ │ If no quality improvement detected                   │   │  │  ┃
┃ │ │ │   → STOP (diminishing returns)                      │   │  │  ┃
┃ │ │ └────────────────────────────────────────────────────────┘   │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ If continue = True:                                           │  │  ┃
┃ │ │   refined_queries: ["gap-focused query 1", "query 2", ...]  │  │  ┃
┃ │ │   priority_focus: "what to prioritize next"                  │  │  ┃
┃ │ │   → Loop back to Specialized Search Agents                  │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ System Prompt: reflexion_prompt.txt                           │  │  ┃
┃ │ │ Temperature: 0.5 (moderate for balanced critique)             │  │  ┃
┃ │ │ Max Iterations: 3-5 (configurable)                            │  │  ┃
┃ │ └───────────────────────────────────────────────────────────────┘  │  ┃
┃ │                                                                     │  ┃
┃ │ [Reflexion Loop: Up to 3-5 iterations until quality threshold]    │  ┃
┃ └─────────────────────────┬──────────────────────────────────────────┘  ┃
┃                           │ Step 4: Quality Verification Complete
┃                           │ Research meets quality threshold
┃                           ▼
┃ ┌─────────────────────────────────────────────────────────────────────┐  ┃
┃ │ AGENT 1 (AGAIN): Master Planning Agent (Synthesis Mode)            │  ┃
┃ │ ┌───────────────────────────────────────────────────────────────┐  │  ┃
┃ │ │ synthesize_report() with validated findings:                 │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ Input:  Validated findings, original query                   │  │  ┃
┃ │ │ Process:                                                       │  │  ┃
┃ │ │   1. Filter: Only findings with score >= 0.50                │  │  ┃
┃ │ │   2. Organize findings into thematic groups                  │  │  ┃
┃ │ │   3. Create narrative structure (sections, subsections)      │  │  ┃
┃ │ │   4. Write coherent paragraphs with evidence                 │  │  ┃
┃ │ │   5. Insert citations: [Source Title (Reliability: 0.82)](url)│  │  ┃
┃ │ │   6. Add executive summary                                    │  │  ┃
┃ │ │   7. Compile source references with scores                   │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ Output: Final Markdown Report                                 │  │  ┃
┃ │ │ # Research Report: [Query]                                    │  │  ┃
┃ │ │ ## Executive Summary                                          │  │  ┃
┃ │ │ ...                                                             │  │  ┃
┃ │ │ ## Key Findings                                               │  │  ┃
┃ │ │ ...                                                             │  │  ┃
┃ │ │ ## Sources & References                                       │  │  ┃
┃ │ │ [1] Source Title (Reliability: 0.85) - [Link]                │  │  ┃
┃ │ │                                                                 │  │  ┃
┃ │ │ Temperature: 0.4 (moderate for natural narrative)             │  │  ┃
┃ │ └───────────────────────────────────────────────────────────────┘  │  ┃
┃ └─────────────────────────┬──────────────────────────────────────────┘  ┃
┃                           │ Step 5: Report Complete
┃                           │ Return to user interface
┃                           ▼
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ LLM INFERENCE LAYER (Together AI)                                         ┃
┃                                                                             ┃
┃ Primary Model:   Llama-3.1-70B-Instruct-Turbo                            ┃
┃ Alternative:     Llama-3.1-8B-Instruct-Turbo (fast mode)                ┃
┃ Fallback:        Mixtral-8x7B-Instruct                                   ┃
┃                                                                             ┃
┃ All agents communicate with LLM via:                                      ┃
┃ • messages: [{"role": "user|system", "content": "..."}]                 ┃
┃ • temperature: 0.0-0.5 (low for consistency)                             ┃
┃ • max_tokens: 2000-4000 (dependent on task)                              ┃
┃ • Response format: JSON (for parsing by agents)                          ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

---

## Detailed Component Breakdown

### Agent Classes & Inheritance Hierarchy

```python
# Base Abstract Class
BaseAgent (ABC)
├── execute(input_data: Dict) → AgentResult
├── get_system_prompt() → str
└── log(message: str) → None

# Concrete Implementations
├── MasterPlannerAgent(BaseAgent)
│   ├── decompose_query(query) → Dict[str, Any]
│   ├── synthesize_report(query, findings) → str
│   └── system_prompt: master_planner_prompt.txt
│
├── WebSearchAgent(BaseAgent)
│   ├── search_exa(query, num_results) → List[Dict]
│   ├── search_tavily(query, num_results) → List[Dict]
│   └── system_prompt: web_search_prompt.txt
│
├── AcademicSearchAgent(BaseAgent)
│   ├── search_arxiv(query, num_results) → List[Dict]
│   └── system_prompt: academic_search_prompt.txt
│
├── TechnicalSearchAgent(BaseAgent)
│   ├── search_github(query, num_results) → List[Dict]
│   ├── search_firecrawl(url) → Dict
│   └── system_prompt: technical_search_prompt.txt
│
├── SourceValidatorAgent(BaseAgent)
│   ├── validate_finding(finding) → Dict[str, Any]
│   ├── _heuristic_validation(finding) → Dict
│   └── system_prompt: source_validator_prompt.txt
│
└── ReflexionAgent(BaseAgent)
    ├── critique(query, findings, iteration) → Dict[str, Any]
    ├── should_continue(quality, iteration) → bool
    └── system_prompt: reflexion_prompt.txt
```

### Core Classes

#### 1. **ResearchResult** (Data Class)
```python
@dataclass
class ResearchResult:
    query: str                      # Original research query
    report: str                     # Final markdown report
    sources: List[Dict[str, Any]]  # Validated sources with scores
    metadata: Dict[str, Any]        # Execution metadata
    iterations: int                 # Reflexion iterations used
    created_at: str                 # ISO timestamp
```

#### 2. **AgentResult** (Data Class)
```python
@dataclass
class AgentResult:
    success: bool                   # Execution succeeded
    content: Any                    # Agent output (varies by type)
    agent_name: str                # Name of executing agent
    metadata: Dict[str, Any]        # Additional execution info
    error: Optional[str]            # Error message if failed
```

#### 3. **DeepResearchOrchestrator** (Main Class)
```python
class DeepResearchOrchestrator:
    def __init__(
        search_provider: str = "exa",      # Exa or Tavily
        max_iterations: int = 3,           # Max reflexion loops
        verbose: bool = True               # Logging enabled
    )
    
    def research(query: str) -> ResearchResult:
        # Main entry point
        # Returns complete research result
```

### LLM Client Configuration

```python
class LLMClient:
    # Base URL
    api_endpoint: str = "https://api.together.xyz/inference/v1/chat/completions"
    
    # Model Configuration
    default_model: str = "meta-llama/Llama-3.1-70B-Instruct-Turbo"
    
    # Call Parameters by Agent Type
    AGENT_CONFIGS = {
        "decomposition": {
            "temperature": 0.3,      # Lower = consistent decomposition
            "max_tokens": 1500
        },
        "search": {
            "temperature": 0.0,      # Deterministic for APIs
            "max_tokens": 2000
        },
        "validation": {
            "temperature": 0.2,      # Low for consistent scoring
            "max_tokens": 1000
        },
        "reflexion": {
            "temperature": 0.5,      # Moderate for balanced critique
            "max_tokens": 1500
        },
        "synthesis": {
            "temperature": 0.4,      # Moderate for natural narrative
            "max_tokens": 4000
        }
    }
    
    def chat(
        messages: List[Dict],
        system_prompt: str = "",
        temperature: float = 0.3,
        max_tokens: int = 2000
    ) -> ChatCompletionResponse:
        # LLM inference call
```

---

## Workflow Execution Flow

### Complete Execution Timeline

```
┌─────────────────────────────────────────────────────────────────────────┐
│ EXECUTION TIMELINE: "What are the latest AI agent architectures?"      │
└─────────────────────────────────────────────────────────────────────────┘

TIME    PHASE                   AGENT          ACTION              OUTPUT
─────   ──────────────────────  ─────────────  ────────────────    ──────────
0s      Initialization          Orchestrator   Create session      session_id
                                               Load LLM client     llm_ready

2s      Phase 1:                Master         Decompose query     sub_queries:
        Query Decomposition     Planner        • Analyze intent    [
                                               • Identify themes   "AI 2024",
                                               • Create subqueries "agent papers",
                                                                   "open source agents"
                                                                   ]

5s      Phase 2:                Web Search     Search Exa          [
        Parallel Search         Agent          • 5 results         source_1,
        (Concurrent)                                               source_2,
                                Academic       Search ArXiv        source_3
                                Search Agent   • 5 papers          ]
                                
                                Technical      Search GitHub       [
                                Search Agent   • 5 repos           source_4,
                                                                   source_5
                                                                   ]
                                Total: 15 findings gathered

15s     Phase 3:                Source         Validate each       validated:
        Source Validation       Validator      finding:            [
                                               • Check credibility {
                                               • Score content    source_1: 0.85
                                               • Assess veracity  source_2: 0.72
                                               • Rate 0-1         source_3: 0.90
                                                                  }
                                                                   ]

25s     Phase 4:                Reflexion      Critique findings:  {
        Quality Assessment      Agent          • Quality score    quality: 0.76
                                               • Coverage check   coverage: "partial"
                                               • Gap analysis     gaps: [
                                               • Continue?        "implementation",
                                                                  "challenges"
                                                                  ]
                                                                  continue: true
                                                                  }

28s     Phase 2b:               (Repeat)       2nd iteration       refined_results
        Refined Search                        Searches (3 more)   + new findings

35s     Phase 3b:               Source         Re-validate all     updated_scores
        Re-Validation           Validator      findings

40s     Phase 4b:               Reflexion      2nd critique        {
        Quality Check           Agent                              quality: 0.83
                                                                  coverage: "complete"
                                                                  continue: false
                                                                  }

42s     Phase 5:                Master         Synthesize:         Final Report
        Report Synthesis        Planner        • Organize themes   ────────────
                                               • Write narrative   # AI Agent
                                               • Add citations     Architectures
                                               • Format markdown   
                                                                   ## Overview
                                                                   ...
                                                                   ## Sources
                                                                   [1] Source...

48s     Finalization            Orchestrator   Package result       ResearchResult:
                                               Return to UI        • report
                                                                   • sources
                                                                   • metadata
                                                                   • iterations: 2
```

**Total Execution Time**: ~48 seconds (including parallel operations)
**Key Metrics**:
- Sub-queries generated: 4
- Total searches: 3 (web + academic + technical)
- Initial findings: 15
- Reflexion iterations: 2
- Final report length: ~3500 words
- Sources included: 12 (score ≥ 0.50)

---

## Key Innovations

### 1. **Multi-Agent Specialization**
Each agent has a specific expertise domain rather than one general-purpose agent:
- **Master Planner**: Strategic orchestration and synthesis
- **Search Agents**: Domain-specific retrieval (web, academic, technical)
- **Validator**: Fact-checking and quality scoring
- **Reflexion**: Self-correction and improvement

**Benefit**: Better quality outputs through role specialization

### 2. **Adaptive Query Decomposition**
Rather than simple keyword splitting, DRA performs semantic decomposition:
- Understands query intent and research type
- Assigns queries to optimal search modalities
- Prioritizes findings based on importance
- Plans how to synthesize results

**Benefit**: Comprehensive coverage with minimal redundancy

### 3. **LLM-as-a-Judge Validation**
Uses fine-tuned LLM reasoning for source evaluation rather than simple heuristics:
- Multi-dimensional scoring (credibility, veracity, recency, consistency)
- Claim-level analysis and support verification
- Bias and conflict-of-interest detection
- Transparent, interpretable scores

**Benefit**: Human-like critical thinking applied to thousands of sources

### 4. **Reflexion-Based Iteration**
Implements self-correction loop inspired by recent research:
- Automatic gap detection
- Iterative refinement until quality threshold
- Prevents premature conclusions
- Builds confidence in findings

**Benefit**: Outputs improve over iterations; research depth is verifiable

### 5. **Verifiable Sources & Accountability**
Every claim traces back to source with reliability score:
- Direct links to original sources
- Confidence scores for each source
- Methodology transparency
- Reproducible results

**Benefit**: Supports verification and builds trust

### 6. **Parallel Execution**
Multiple searches execute simultaneously:
- Web + Academic + Technical in parallel
- 3-5x faster than sequential
- Enabled by Kestra orchestration
- Scalable to more search modalities

**Benefit**: Sub-50 second research cycles

---

## Quality Assurance Mechanisms

### 1. **Multi-Level Validation**

```
Source Input
    ↓
[Source Type Validation]
    ↓
[Content Quality Check]
    ↓
[Credibility Assessment]
    ↓
[Veracity Verification]
    ↓
[Consistency Check]
    ↓
[Final Reliability Score]
    ↓
[Output Filtering] (≥ 0.50 threshold)
```

### 2. **Reflexion Loop Safeguards**

```python
# Termination Conditions (any one triggers stop):
conditions = [
    ("Quality threshold", quality_score >= 0.80),
    ("Coverage complete", coverage == "complete"),
    ("Max iterations", iteration >= max_iterations),
    ("Diminishing returns", quality_improvement < 0.05),
    ("No gaps found", len(knowledge_gaps) == 0)
]
```

### 3. **Confidence Scoring**

| Score Range | Interpretation | Include in Report? |
|-------------|----------------|--------------------|
| 0.80-1.00 | Highly reliable | ✅ Primary sources |
| 0.60-0.80 | Generally reliable | ✅ Supporting sources |
| 0.50-0.60 | Questionable | ✅ With caveats |
| 0.00-0.50 | Unreliable | ❌ Excluded |

### 4. **Coverage Verification**

The Reflexion agent verifies:
- **Query Coverage**: Does research answer the original question?
- **Source Diversity**: Are sources from different domains?
- **Temporal Coverage**: Recent + foundational sources mixed?
- **Methodological Balance**: Theory + practice + implementation?

---

## Conclusion

The Deep Research Agent represents a paradigm shift in how LLM-powered systems conduct research. By combining specialized agents, intelligent query decomposition, rigorous validation, and iterative self-correction, DRA produces **verifiable, comprehensive, and trustworthy research reports** that exceed what single-agent or simple retrieval systems can achieve.

The architecture is:
- **Scalable**: New agents can be added for new domains
- **Auditable**: Every decision is traceable and explainable
- **Adaptive**: Self-corrects based on quality metrics
- **Verifiable**: Sources are scored and linked
- **Efficient**: Parallel execution achieves 50-second research cycles

This methodology addresses the core challenge of LLM-based research: combining reasoning capability with verifiable, up-to-date information, while maintaining transparency and allowing human oversight at every stage.
