from typing import TypedDict, Dict, List
import json
import re
from datetime import datetime
from groq import Groq
 
import os
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
class DebateState(TypedDict):
    topic: str
    team1: str
    team2: str
    round_number: int
    current_turn: str
    memory: List[str]
    transcript: List[Dict]
    last_argument: str
    coherence_issues: List[str]
    final_result: Dict
    log_entries: List[Dict]
    debate_complete: bool
 
# USER INPUT NODE

def UserInputNode(state: DebateState):
    context = input("Enter topic for debate: ").strip()

    word_count = len(context.split())
    if word_count < 3 or word_count > 500:
        raise ValueError("Invalid input: topic must be between 3 and 100 words")

    chat_completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": (
                   "You are a debate topic organizer.\n\n"
                    "From the given context, extract:\n"
                    "1. The main debate topic.\n"
                    "2. Exactly two debaters names that matches best with the topic and choose the name explicilty from context if given  . avoid adding  outside information .\n\n"

                    "Output EXACTLY three lines in this format:\n"
                    "TOPIC: <text>\n"
                    "debater1: <text>\n"
                    "debater: <text>\n\n"
                    "Output ONLY these three lines."
                )
            },
            {"role": "user", "content": context}
        ],
        temperature=0.0,
        max_tokens=100,
        top_p=1,
        stream=True
    )

    response_content = ""
    for chunk in chat_completion:
        chunk_content = getattr(chunk.choices[0].delta, "content", "")
        if chunk_content:
            response_content += chunk_content

    clean_text = re.sub(r"<think>.*?</think>", "", response_content, flags=re.DOTALL).strip()

    topic = team1 = team2 = ""
    for line in clean_text.splitlines():
        if line.startswith("TOPIC:"):
            topic = line.replace("TOPIC:", "").strip()
        elif line.startswith("debater1:"):
            team1 = line.replace("debater1:", "").strip()
        elif line.startswith("debater2:"):
            team2 = line.replace("debater2:", "").strip()

    if team1 == "" or team2 == "":
        raise ValueError("Invalid debate setup: two teams are required")

    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "node": "UserInputNode",
        "action": "topic_initialized",
        "data": {"topic": topic, "team1": team1, "team2": team2}
    }

    return {
        **state,
        "topic": topic,
        "team1": team1,
        "team2": team2,
        "round_number":0,
        "current_turn": "",
        "memory": [],
        "transcript": [],
        "coherence_issues": [],
        "log_entries": [log_entry]
    }
    

 
# ROUNDS CONTROLLER NODE
 
def RoundsControllerNode(state: DebateState):
    round_num = state["round_number"]
    current_turn = state["current_turn"]

    # ✅ Stop condition
    if round_num > 8:
        return {
            **state,
            "current_turn": "Judge"
        }

    # ✅ Initial entry
    if current_turn == "":
        return {
            **state,
            "current_turn": "AgentA",
            "round_number": round_num+1
        }

    # ✅ AgentA → AgentB (same round)
    if current_turn == "AgentA":
        return {
            **state,
            "current_turn": "AgentB",
            "round_number": round_num+1
        }

    # ✅ AgentB → AgentA (next round)
    if current_turn == "AgentB":
        return {
            **state,
            "current_turn": "AgentA",
            "round_number": round_num + 1
        }
 
    raise ValueError(f"Invalid current_turn: {current_turn}")
 
# AGENT A NODE
 
def AgentANode(state: DebateState):
    """AgentA generates arguments for team1."""
     
 
    if state.get("debate_complete", False):
        print("[AgentA] Skipping - debate already complete")
        return state

    if state["current_turn"] != "AgentA":
        print("out-of-order call ")
        return state

    
 
    memory = state["memory"][-4:] if len(state["memory"]) > 0 else []

    context_text = f"Topic: {state['topic']}\nTeam: {state['team1']}\nMemory: {' | '.join(memory) if memory else 'None'}"

    chat_completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": (
                     "You are a debate agent. You must argue to win.\n"
                    "Use the debate topic, your team name, and the memory of the last 2 exchanges if memory is empty ignore memory and argue using the team name.\n"
                    "Do NOT repeat any arguments already in memory.\n"
                    "Generate ONE coherent, strong point to advance your team's position."
                )
            },
            {"role": "user", "content": context_text}
        ],
        temperature=0.7,
        max_tokens=150,
        top_p=1,
        stream=True
    )

    argument = ""
    for chunk in chat_completion:
        chunk_content = getattr(chunk.choices[0].delta, "content", "")
        if chunk_content:
            argument += chunk_content

    argument = re.sub(r"<think>.*?</think>", "", argument, flags=re.DOTALL).strip()

    print(f"\n[Round {state['round_number']}] AgentA ({state['team1']}): {argument}")

    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "node": "AgentANode",
        "action": "argument_generated",
        "data": {
            "round": state["round_number"],
            "team": state["team1"],
            "argument": argument
        }
    }

    transcript_entry = {
        "round": state["round_number"],
        "agent": "AgentA",
        "team": state["team1"],
        "argument": argument
    }

    return {
        **state,
        "last_argument": argument,
        "transcript": state["transcript"] + [transcript_entry],
        "log_entries": state["log_entries"] + [log_entry]
    }


def AgentBNode(state: DebateState):
    """AgentB generates arguments for team2."""
     
 
    if state.get("debate_complete", False):
        print("[AgentB] Skipping - debate already complete")
        return state

    if state["current_turn"] != "AgentB":
        print("out-of-order call ")
        return state

     

 
    memory = state["memory"][-4:] if len(state["memory"]) > 0 else []

    context_text = f"Topic: {state['topic']}\nTeam: {state['team2']}\nMemory: {' | '.join(memory) if memory else 'None'}"

    chat_completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a debate agent. You must argue to win.\n"
                    "Use the debate topic, your team name, and the memory of the last 2 exchanges.\n"
                    "Do NOT repeat any arguments already in memory.\n"
                    "Generate ONE coherent, strong point to advance your team's position."
                )
            },
            {"role": "user", "content": context_text}
        ],
        temperature=0.7,
        max_tokens=150,
        top_p=1,
        stream=True
    )

    argument = ""
    for chunk in chat_completion:
        chunk_content = getattr(chunk.choices[0].delta, "content", "")
        if chunk_content:
            argument += chunk_content

    argument = re.sub(r"<think>.*?</think>", "", argument, flags=re.DOTALL).strip()

    print(f"\n[Round {state['round_number']}] AgentB ({state['team2']}): {argument}")

    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "node": "AgentBNode",
        "action": "argument_generated",
        "data": {
            "round": state["round_number"],
            "team": state["team2"],
            "argument": argument
        }
    }

    transcript_entry = {
        "round": state["round_number"],
        "agent": "AgentB",
        "team": state["team2"],
        "argument": argument
    }

    return {
        **state,
        "last_argument": argument,
        "transcript": state["transcript"] + [transcript_entry],
        "log_entries": state["log_entries"] + [log_entry]
    }

 
# MEMORY NODE
 
def MemoryNode(state: DebateState):
    """Maintains structured summary and updates after each turn."""

    last_arg = state.get("last_argument", "")
    
    if not last_arg:
        return state
    
    current_turn = state["current_turn"]
    team = state["team1"] if current_turn == "AgentB" else state["team2"]
    
    # Check for repetition BEFORE adding to memory
    is_repetitive = any(
        last_arg.lower() in mem.lower() or mem.lower() in last_arg.lower()
        for mem in state["memory"]
    )
    
    if is_repetitive:
        issue = f"Round {state['round_number']}: REJECTED - Repetitive argument detected"
        
        print(f"❌ {issue}")
        print(f"   Argument: {last_arg[:100]}...")
        print(f"   Action: Argument REJECTED, not added to memory")
        
        # Add to coherence issues but DON'T add to memory
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "node": "MemoryNode",
            "action": "argument_rejected",
            "data": {
                "reason": "repetitive_argument",
                "rejected_argument": last_arg,
                "team": team
            }
        }
        
        return {
            **state,
            "coherence_issues": state["coherence_issues"] + [issue],
            "log_entries": state["log_entries"] + [log_entry],
            "last_argument": "",  # Clear the rejected argument
            "retry_count": state.get("retry_count", 0) + 1
        }
    
    # If not repetitive, add to memory normally
    memory_entry = f"{team}: {last_arg}"
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "node": "MemoryNode",
        "action": "memory_updated",
        "data": {
            "memory_size": len(state["memory"]) + 1,
            "repetition_detected": False
        }
    }
    
    print(f"✅ Argument accepted and added to memory")
    
    return {
        **state,
        "memory": state["memory"] + [memory_entry],
        "log_entries": state["log_entries"] + [log_entry],
        "retry_count": 0  # Reset retry count on success
    }
 
# JUDGE NODE
 
def JudgeNode(state: DebateState):
    """Aggregates debate, validates coherence, and declares winner."""
    
    print("\n" + "="*80)
    print("JUDGING DEBATE...")
    print("="*80)

     

    
    conversation = "\n\n".join([
        f"[Round {entry['round']}] {entry['agent']} ({entry['team']}): {entry['argument']}"
        for entry in state["transcript"]
    ])

    context_text = f"Full Debate Conversation:\n{conversation}"

    chat_completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a debate judge.\n\n"
                    "Your tasks:\n"
                    "1. Validate logical progression and coherence of arguments.\n"
                    "2. Identify contradictions or topic drift.\n"
                    "3. Produce a concise debate summary.\n"
                    "4. Declare a winner (AgentA or AgentB).\n"
                    "5. Provide a clear logical justification.\n\n"
                    "Output format:\n"
                    "SUMMARY:\n"
                    "<summary>\n\n"
                    "WINNER:\n"
                    "<AgentA or AgentB>\n\n"
                    "REASON:\n"
                    "<justification>"
                )
            },
            {"role": "user", "content": context_text}
        ],
        temperature=0.0,
        max_tokens=200,
        top_p=1,
        stream=True
    )

    result = ""
    for chunk in chat_completion:
        chunk_content = getattr(chunk.choices[0].delta, "content", "")
        if chunk_content:
            result += chunk_content

    result = re.sub(r"<think>.*?</think>", "", result, flags=re.DOTALL).strip()

   
    summary = winner = reason = ""
    lines = result.split("\n\n")
    for section in lines:
        if section.startswith("SUMMARY:"):
            summary = section.replace("SUMMARY:", "").strip()
        elif section.startswith("WINNER:"):
            winner = section.replace("WINNER:", "").strip()
        elif section.startswith("REASON:"):
            reason = section.replace("REASON:", "").strip()

    print("\n" + "="*80)
    print("FINAL JUDGMENT")
    print("="*80)
    print(f"\nSUMMARY:\n{summary}")
    print(f"\nWINNER: {winner}")
    print(f"\nREASON:\n{reason}")
    print("="*80)

    final_result = {
        "summary": summary,
        "winner": winner,
        "reason": reason,
        "coherence_issues": state["coherence_issues"]
    }

    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "node": "JudgeNode",
        "action": "judgment_rendered",
        "data": final_result
    }

    print("[JudgeNode] Completed successfully")

    return {
        **state,
        "final_result": final_result,
        "log_entries": state["log_entries"] + [log_entry],
        "debate_complete": True
    }
def route_from_controller(state: DebateState):
    """Routes from controller to appropriate agent or judge."""
    transcript_len = len(state["transcript"])
    debate_complete = state.get("debate_complete", False)
    current_turn = state["current_turn"]


 
    if debate_complete:
        print("[Route] ERROR: Debate already complete but still routing!")
        return "judge"   


    if transcript_len >= 8:

        return "judge"
    if current_turn == "AgentA":
        return "agentA"
    elif current_turn == "AgentB":
        return "agentB"
    elif current_turn == "Judge":
        return "judge"
    else:
        raise ValueError(f"Invalid current_turn: {current_turn}")

def LoggerNode(state: DebateState):
    """Writes all state transitions to persistent log file."""

    print("\n[LoggerNode] Writing logs to file...")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"debate_log_{timestamp}.json"

    log_data = {
        "debate_metadata": {
            "topic": state["topic"],
            "team1": state["team1"],
            "team2": state["team2"],
            "total_rounds": 8,
            "timestamp": timestamp
        },
        "transcript": state["transcript"],
        "coherence_issues": state["coherence_issues"],
        "final_result": state.get("final_result", {}),
        "log_entries": state["log_entries"]
    }

    with open(log_filename, "w") as f:
        json.dump(log_data, f, indent=2)

    print(f"✅ Full debate log saved to: {log_filename}")
    print("[LoggerNode] Completed successfully")

    return state