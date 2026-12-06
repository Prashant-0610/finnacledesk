"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of Gemini Content objects
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list  # list of step dicts for "What I did"
    reply: str  # final text answer
    tool_results: list  # list of {"name": str, "data": any}
    last_tool_calls: list  # tool calls from the last model response


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Define model_step inside answer() so it has access to session and asker_id
    async def model_step(state: AgentState) -> AgentState:
        """Call the model with current conversation and available tools."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Append model's response to conversation
        state["conversation"].append(result["content"])
        
        # Add token counts
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Add step for this AI call
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # If model returned text, set it as reply
        if result["text"]:
            state["reply"] = result["text"]
        
        # Store tool calls for routing decision
        state["last_tool_calls"] = result["tool_calls"]
        
        return state
    
    async def tool_step_node(state: AgentState) -> AgentState:
        """Call the tools the model requested."""
        calls_and_results = []
        
        for call in state["last_tool_calls"]:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                # Only add successful results to tool_results
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as e:
                result = e
            
            seconds = round(time.time() - start, 2)
            state["steps"].append(tool_step(call.name, result, seconds))
            calls_and_results.append((call, result))
        
        # Add tool results to conversation for the model's next turn
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    def should_continue(state: AgentState) -> str:
        """Route to tool_step if model wants tools and under limit, else END."""
        if state["last_tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tool_step"
        return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_node)
    
    graph.add_edge(START, "model_step")
    graph.add_edge("tool_step", "model_step")
    graph.add_conditional_edges("model_step", should_continue)
    
    app = graph.compile()
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "reply": "",
        "tool_results": [],
        "last_tool_calls": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return in the format handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
