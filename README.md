# ATG Debate Assignment

A multi-agent debate system using LangGraph and Groq's LLaMA model to orchestrate structured debates between AI agents.

## Overview

This system creates automated debates where two AI agents argue opposing sides of a topic, while additional nodes handle memory management, round control, and final judgment.

## Installation

### Prerequisites
- Python 3.8+
- Groq API key

### Install Dependencies
```bash
pip install -r requirements.txt
```

Required packages:
```
groq
langgraph
graphviz
```

 
```

## Usage

### Run the Debate System
```bash
python debate_system.py
```

The system will prompt you to enter a debate topic:
```
Enter topic for debate: AI vs Humans in creativity
```

### Input Format
- **Minimum:** 3 words
- **Maximum:** 500 words
- **Format:** Natural language topic description
 
 

## Architecture

### Node Structure (DAG)

```
UserInputNode (Topic Extraction)
       ↓
RoundsControllerNode (Flow Control)
       ↓
   ┌───────┐
   ↓       ↑
AgentA → AgentB (8 rounds max)
   ↓       ↓
MemoryNode (Repetition Check)
       ↓
RoundsControllerNode
       ↓
   JudgeNode (Final Verdict)
```

### Node Roles

**1. UserInputNode**
- Extracts debate topic and team names from user input
- Uses LLaMA 3.1 to parse natural language into structured format
- Validates input length (3-500 words)

**2. RoundsControllerNode**
- Controls debate flow and turn alternation
- Manages up to 8 rounds
- Routes to Judge after final round
- Logic:
  - Empty turn → AgentA
  - AgentA → AgentB
  - AgentB → AgentA
  - Round 8+ → Judge

**3. AgentANode (Team 1)**
- Generates arguments for team1
- Uses last 4 memory entries for context
- Avoids argument repetition
- Model: LLaMA 3.1-8B (temp=0.7, max_tokens=150)

**4. AgentBNode (Team 2)**
- Generates arguments for team2
- Uses last 4 memory entries for context
- Responds to AgentA's points
- Model: LLaMA 3.1-8B (temp=0.7, max_tokens=150)

**5. MemoryNode**
- Maintains debate history
- Detects and rejects repetitive arguments
- Stores accepted arguments as: "Team: argument"
- Logs coherence issues

**6. JudgeNode**
- Reviews full debate transcript
- Validates logical coherence
- Identifies contradictions and topic drift
- Declares winner with justification
- Output format:
  - SUMMARY
  - WINNER (AgentA or AgentB)
  - REASON

## State Structure

```python
DebateState = {
    "topic": str,              # Main debate topic
    "team1": str,              # First team name
    "team2": str,              # Second team name
    "round_number": int,       # Current round (0-8)
    "current_turn": str,       # "AgentA", "AgentB", or "Judge"
    "memory": List[str],       # Debate history
    "transcript": List[Dict],  # Full conversation log
    "last_argument": str,      # Most recent argument
    "coherence_issues": List,  # Detected problems
    "final_result": Dict,      # Judge's verdict
    "log_entries": List[Dict], # Detailed logs
    "debate_complete": bool    # End flag
}
```

 
### Viewing Logs
Check console output for:
- Round-by-round arguments
- Memory acceptance/rejection messages
- Final judgment with winner and reasoning

## Running Tests

```bash
cd test
python test.py
```

### Test Cases
Unit Tests

Covers critical functionalities:

1.Out-of-Turn Rejection (AgentA and AgentB)

2.Invalid Turn Handling

3.Turn Alternation Logic

4.Memory Duplicate Detection

5.Memory Updates Properly

6.Judge Node Validation

 
 
 