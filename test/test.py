import sys
import os
import io
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
 

 
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

from nodes.node import (
    UserInputNode,
    RoundsControllerNode,
    AgentANode,
    AgentBNode,
    MemoryNode,
    JudgeNode
)
print("="*80)
print("DEBATE SYSTEM - UNIT TESTS")
print("="*80)

 
print("\n" + "="*80)
print("TEST 1: AgentA Out-of-Turn Rejection")
print("="*80)

state_test1 = {
    "topic": "AI vs Humans in Creativity",
    "team1": "TeamA",
    "team2": "TeamB",
    "round_number": 1,
    "current_turn": "AgentB",  # ❌ Wrong turn - should be AgentA
    "memory": [],
    "transcript": [],
    "last_argument": "",
    "coherence_issues": [],
    "final_result": {},
    "log_entries": [],
    "debate_complete": False
}

print(f"Current turn: {state_test1['current_turn']}")
print("Calling AgentANode when turn is AgentB...")

new_state_A = AgentANode(state_test1)

# Check if state remained unchanged
if (new_state_A["transcript"] == state_test1["transcript"] and 
    new_state_A["log_entries"] == state_test1["log_entries"] and
    len(new_state_A["transcript"]) == 0):
    print("✅ TEST PASSED: AgentA correctly rejected out-of-turn call")
    print("   State remained unchanged")
else:
    print("❌ TEST FAILED: AgentA executed when it shouldn't have")
    print(f"   Transcript length: {len(new_state_A['transcript'])}")

# =============================================================================
# TEST 2: AgentB Out-of-Turn Rejection
# =============================================================================
print("\n" + "="*80)
print("TEST 2: AgentB Out-of-Turn Rejection")
print("="*80)

state_test2 = {
    "topic": "AI vs Humans in Creativity",
    "team1": "TeamA",
    "team2": "TeamB",
    "round_number": 1,
    "current_turn": "AgentA",  # ❌ Wrong turn - should be AgentB
    "memory": [],
    "transcript": [],
    "last_argument": "",
    "coherence_issues": [],
    "final_result": {},
    "log_entries": [],
    "debate_complete": False
}

print(f"Current turn: {state_test2['current_turn']}")
print("Calling AgentBNode when turn is AgentA...")

new_state_B = AgentBNode(state_test2)

# Check if state remained unchanged
if (new_state_B["transcript"] == state_test2["transcript"] and 
    new_state_B["log_entries"] == state_test2["log_entries"] and
    len(new_state_B["transcript"]) == 0):
    print("✅ TEST PASSED: AgentB correctly rejected out-of-turn call")
    print("   State remained unchanged")
else:
    print("❌ TEST FAILED: AgentB executed when it shouldn't have")
    print(f"   Transcript length: {len(new_state_B['transcript'])}")

# =============================================================================
# TEST 3: RoundsController Invalid Turn
# =============================================================================
print("\n" + "="*80)
print("TEST 3: RoundsController with Invalid Turn")
print("="*80)

state_test3 = {
    "topic": "AI vs Humans in Creativity",
    "team1": "TeamA",
    "team2": "TeamB",
    "round_number": 1,
    "current_turn": "InvalidTurn",  # ❌ Invalid value
    "memory": [],
    "transcript": [],
    "last_argument": "",
    "coherence_issues": [],
    "final_result": {},
    "log_entries": [],
    "debate_complete": False
}

print(f"Current turn: {state_test3['current_turn']}")
print("Calling RoundsControllerNode with invalid turn...")

try:
    RoundsControllerNode(state_test3)
    print("❌ TEST FAILED: Should have raised ValueError but didn't")
except ValueError as e:
    print(f"✅ TEST PASSED: Caught expected ValueError")
    print(f"   Error message: {e}")
except Exception as e:
    print(f"⚠️  TEST UNCERTAIN: Caught unexpected exception: {type(e).__name__}")
    print(f"   Error: {e}")

 
# TEST 4: Turn Alternation Logic
 
print("\n" + "="*80)
print("TEST 4: Turn Alternation Logic")
print("="*80)

state_test4 = {
    "topic": "AI vs Humans in Creativity",
    "team1": "TeamA",
    "team2": "TeamB",
    "round_number": 1,
    "current_turn": "AgentA",
    "memory": [],
    "transcript": [],
    "last_argument": "",
    "coherence_issues": [],
    "final_result": {},
    "log_entries": [],
    "debate_complete": False
}

print("Step 1: AgentA's turn → should switch to AgentB")
result1 = RoundsControllerNode(state_test4)
if result1["current_turn"] == "AgentB" and result1["round_number"] == 2:
    print("✅ Correct: AgentA → AgentB, round incremented to 2")
else:
    print(f"❌ Wrong: current_turn={result1['current_turn']}, round={result1['round_number']}")

print("\nStep 2: AgentB's turn → should switch to AgentA")
state_test4_b = result1.copy()
state_test4_b["current_turn"] = "AgentB"
result2 = RoundsControllerNode(state_test4_b)
if result2["current_turn"] == "AgentA" and result2["round_number"] == 3:
    print("✅ Correct: AgentB → AgentA, round incremented to 3")
else:
    print(f"❌ Wrong: current_turn={result2['current_turn']}, round={result2['round_number']}")

# =============================================================================
# TEST 5: Memory Duplicate Detection
# =============================================================================
from datetime import datetime

# --- Minimal valid DebateState ---
state = {
    "topic": "AI vs Humans in Creativity",
    "team1": "TeamA",
    "team2": "TeamB",
    "round_number": 1,
    "current_turn": "AgentB",  # AgentA is expected for AgentANode
    "memory": [],
    "transcript": [],
    "last_argument": "",
    "coherence_issues": [],
    "final_result": {},
    "log_entries": [],
    "debate_complete": False
}

 
print("Testing AgentANode out-of-turn...")
new_state_A = AgentANode(state)
if new_state_A["transcript"] == state["transcript"] and new_state_A["log_entries"] == state["log_entries"]:
    print("✅ AgentANode correctly skipped out-of-turn")
else:
    print("❌ AgentANode did NOT skip as expected")

# --- Test AgentBNode out-of-turn ---
print("\nTesting AgentBNode out-of-turn...")
state["current_turn"] = "AgentA"  # AgentB's turn is expected
new_state_B = AgentBNode(state)
if new_state_B["transcript"] == state["transcript"] and new_state_B["log_entries"] == state["log_entries"]:
    print("✅ AgentBNode correctly skipped out-of-turn")
else:
    print("❌ AgentBNode did NOT skip as expected")

# --- Test RoundsControllerNode with invalid turn ---
print("\nTesting RoundsControllerNode with invalid turn...")
state["current_turn"] = "InvalidTurn"
try:
    RoundsControllerNode(state)
except ValueError as e:
    print("✅ Caught expected error:", e)
else:
    print("❌ RoundsControllerNode did NOT raise error as expected")


# =============================================================================
# TEST 6: Memory Updates After Turn
# =============================================================================
print("\n" + "="*80)
print("TEST 6: Memory Updates After Turn")
print("="*80)

state_test6 = {
    "topic": "AI vs Humans in Creativity",
    "team1": "TeamA",
    "team2": "TeamB",
    "round_number": 2,
    "current_turn": "AgentB",  # AgentA just spoke
    "memory": [],
    "transcript": [],
    "last_argument": "This is a unique argument about creativity",
    "coherence_issues": [],
    "final_result": {},
    "log_entries": [],
    "debate_complete": False
}

print(f"Initial memory size: {len(state_test6['memory'])}")
print("Calling MemoryNode...")

result6 = MemoryNode(state_test6)

if len(result6["memory"]) == len(state_test6["memory"]) + 1:
    print("✅ TEST PASSED: Memory updated")
    print(f"   New memory size: {len(result6['memory'])}")
    print(f"   Memory entry: {result6['memory'][-1]}")
else:
    print("❌ TEST FAILED: Memory not updated correctly")
    print(f"   Expected size: {len(state_test6['memory']) + 1}")
    print(f"   Actual size: {len(result6['memory'])}")


print("="*80)
print("TEST: JudgeNode Output Format and Justification")
print("="*80)

# =============================================================================
# TEST 1: JudgeNode with Mock Transcript (Structure Validation)
# =============================================================================
print("\n" + "="*80)
print("TEST 1: JudgeNode Output Structure Validation")
print("="*80)

# Create a mock state with sample debate transcript
mock_state = {
    "topic": "Should AI be regulated like medicine?",
    "team1": "Scientist",
    "team2": "Philosopher",
    "round_number": 9,
    "current_turn": "Judge",
    "memory": [
        "Scientist: AI requires regulation for safety",
        "Philosopher: Regulation may stifle innovation",
        "Scientist: Medical precedent shows regulation works",
        "Philosopher: AI evolves too quickly for regulation"
    ],
    "transcript": [
        {
            "round": 1,
            "agent": "AgentA",
            "team": "Scientist",
            "argument": "AI systems require regulatory oversight to ensure public safety and prevent catastrophic failures."
        },
        {
            "round": 1,
            "agent": "AgentB",
            "team": "Philosopher",
            "argument": "Heavy regulation may stifle philosophical and ethical exploration of AI capabilities."
        },
        {
            "round": 2,
            "agent": "AgentA",
            "team": "Scientist",
            "argument": "Historical precedent shows that medical regulation has successfully protected patients while allowing innovation."
        },
        {
            "round": 2,
            "agent": "AgentB",
            "team": "Philosopher",
            "argument": "Innovation thrives in environments with minimal regulatory burden and maximum creative freedom."
        }
    ],
    "last_argument": "",
    "coherence_issues": [],
    "final_result": {},
    "log_entries": [],
    "debate_complete": False
}

print(f"Topic: {mock_state['topic']}")
print(f"Transcript length: {len(mock_state['transcript'])} arguments")
print("\nCalling JudgeNode...\n")

# Run JudgeNode (Note: This will make an actual API call)
try:
    result_state = JudgeNode(mock_state)
    
    print("\n" + "="*80)
    print("VALIDATING OUTPUT STRUCTURE")
    print("="*80)
    
    # Check if final_result exists
    if "final_result" not in result_state:
        print("❌ FAIL: 'final_result' key missing from state")
    else:
        final_result = result_state["final_result"]
        
        # Required fields
        required_fields = ["summary", "winner", "reason", "coherence_issues"]
        
        print("\n📋 Checking Required Fields:")
        all_present = True
        
        for field in required_fields:
            if field in final_result:
                print(f"   ✅ '{field}' present")
            else:
                print(f"   ❌ '{field}' MISSING")
                all_present = False
        
        if all_present:
            print("\n✅ TEST PASSED: All required fields present")
        else:
            print("\n❌ TEST FAILED: Some required fields missing")
        
        # =================================================================
        # TEST 2: Content Validation
        # =================================================================
        print("\n" + "="*80)
        print("TEST 2: Content Validation")
        print("="*80)
        
        # Check summary exists and is not empty
        print("\n📝 Summary Validation:")
        if "summary" in final_result:
            summary = final_result["summary"]
            if summary and len(summary.strip()) > 0:
                print(f"   ✅ Summary present ({len(summary)} characters)")
                print(f"   Content: {summary[:100]}...")
            else:
                print("   ❌ Summary is empty")
        
        # Check winner is valid
        print("\n🏆 Winner Validation:")
        if "winner" in final_result:
            winner = final_result["winner"]
            valid_winners = ["AgentA", "AgentB"]
            
            # Check if winner contains AgentA or AgentB
            winner_found = False
            for valid in valid_winners:
                if valid in winner:
                    winner_found = True
                    print(f"   ✅ Winner declared: {winner}")
                    break
            
            if not winner_found:
                print(f"   ⚠️  Winner value unexpected: '{winner}'")
                print(f"   Expected: 'AgentA' or 'AgentB'")
        
        # Check reason/justification exists and has substance
        print("\n💭 Reason/Justification Validation:")
        if "reason" in final_result:
            reason = final_result["reason"]
            if reason and len(reason.strip()) > 0:
                word_count = len(reason.split())
                print(f"   ✅ Justification present ({word_count} words, {len(reason)} characters)")
                print(f"   Content: {reason[:150]}...")
                
                # Check if justification has minimum substance
                if word_count >= 10:
                    print("   ✅ Justification has substantial content (10+ words)")
                else:
                    print(f"   ⚠️  Justification seems brief ({word_count} words)")
            else:
                print("   ❌ Justification is empty")
        
        # =================================================================
        # TEST 3: Logical Consistency Check
        # =================================================================
        print("\n" + "="*80)
        print("TEST 3: Logical Consistency")
        print("="*80)
        
        # Check if reason mentions the winner
        if "winner" in final_result and "reason" in final_result:
            winner = final_result["winner"]
            reason = final_result["reason"]
            
            # Extract just AgentA or AgentB
            winner_clean = "AgentA" if "AgentA" in winner else "AgentB" if "AgentB" in winner else ""
            
            if winner_clean and (winner_clean in reason or 
                                 mock_state["team1"] in reason or 
                                 mock_state["team2"] in reason):
                print("   ✅ Justification references the winner or their team")
            else:
                print("   ⚠️  Justification may not clearly explain the winner")
        
        # =================================================================
        # TEST 4: State Updates
        # =================================================================
        print("\n" + "="*80)
        print("TEST 4: State Updates")
        print("="*80)
        
        # Check if debate_complete flag was set
        if result_state.get("debate_complete", False):
            print("   ✅ debate_complete flag set to True")
        else:
            print("   ❌ debate_complete flag not set")
        
        # Check if log entry was added
        if len(result_state["log_entries"]) > len(mock_state["log_entries"]):
            print("   ✅ Log entry added")
            last_log = result_state["log_entries"][-1]
            if last_log["node"] == "JudgeNode":
                print(f"   ✅ Log entry is from JudgeNode")
            print(f"   Timestamp: {last_log.get('timestamp', 'N/A')}")
        else:
            print("   ❌ No log entry added")
        
        # =================================================================
        # FINAL SUMMARY
        # =================================================================
        print("\n" + "="*80)
        print("FINAL TEST SUMMARY")
        print("="*80)
        
        issues = []
        
        # Check all critical requirements
        if "summary" not in final_result or not final_result["summary"]:
            issues.append("Summary missing or empty")
        
        if "winner" not in final_result or not final_result["winner"]:
            issues.append("Winner missing or empty")
        
        if "reason" not in final_result or not final_result["reason"]:
            issues.append("Reason/justification missing or empty")
        elif len(final_result["reason"].split()) < 10:
            issues.append("Justification is too brief (< 10 words)")
        
        if not result_state.get("debate_complete", False):
            issues.append("debate_complete flag not set")
        
        if len(issues) == 0:
            print("\n✅✅✅ ALL TESTS PASSED ✅✅✅")
            print("\nJudgeNode Output:")
            print(f"  • Summary: Present ✓")
            print(f"  • Winner: {final_result.get('winner', 'N/A')} ✓")
            print(f"  • Justification: Present ({len(final_result.get('reason', '').split())} words) ✓")
            print(f"  • Coherence Issues: {len(final_result.get('coherence_issues', []))} ✓")
            print(f"  • State Updated: ✓")
        else:
            print("\n❌ SOME TESTS FAILED ❌")
            print("\nIssues found:")
            for i, issue in enumerate(issues, 1):
                print(f"  {i}. {issue}")
        
except Exception as e:
    print(f"\n❌ ERROR: JudgeNode execution failed")
    print(f"   Exception: {type(e).__name__}")
    print(f"   Message: {e}")
    import traceback
    traceback.print_exc()


# =============================================================================
# TEST 5: Mock Test (No API Call) - Structure Only
# =============================================================================
print("\n" + "="*80)
print("TEST 5: Mock Output Validation (No API)")
print("="*80)

# Create a mock final_result as if JudgeNode produced it
mock_final_result = {
    "summary": "This debate explored AI regulation. Scientist argued for safety-based regulation similar to medicine. Philosopher emphasized innovation and philosophical freedom.",
    "winner": "AgentA",
    "reason": "AgentA (Scientist) presented more concrete, evidence-based arguments with specific regulatory mechanisms and historical precedents. AgentB raised important philosophical questions but offered fewer practical solutions.",
    "coherence_issues": []
}

print("\n📊 Validating Mock Output Structure:")

validation_results = {
    "Has summary": bool(mock_final_result.get("summary")),
    "Summary not empty": len(mock_final_result.get("summary", "")) > 0,
    "Has winner": bool(mock_final_result.get("winner")),
    "Winner is valid": mock_final_result.get("winner") in ["AgentA", "AgentB"],
    "Has reason": bool(mock_final_result.get("reason")),
    "Reason not empty": len(mock_final_result.get("reason", "")) > 0,
    "Reason substantial": len(mock_final_result.get("reason", "").split()) >= 10,
    "Has coherence_issues": "coherence_issues" in mock_final_result
}

all_passed = True
for check, passed in validation_results.items():
    status = "✅" if passed else "❌"
    print(f"   {status} {check}")
    if not passed:
        all_passed = False

if all_passed:
    print("\n✅ Mock validation PASSED: Expected output format is correct")
else:
    print("\n❌ Mock validation FAILED: Expected output format has issues")

print("\n" + "="*80)
print("ALL JUDGE TESTS COMPLETE")
print("="*80)
 