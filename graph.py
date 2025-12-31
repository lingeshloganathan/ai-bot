# from typing import TypedDict, Dict, Any
# from langgraph.graph import StateGraph, END
# from llm import OpenRouterLLM


# # ---------- STATE ----------
# class AgentState(TypedDict):
#     query: str
#     context: Dict[str, Any]
#     response: str


# llm = OpenRouterLLM()


# # ---------- NODE ----------
# def web_assistant_node(state: AgentState) -> AgentState:
#     query = state["query"]
#     context = state.get("context", {}) or {}
#     title = context.get("title", "")
#     url = context.get("url", "")
#     visible_text = context.get("visibleText", "")[:1500]
#     elements = context.get("elements", [])[:20]

#     prompt = f"""
# You are a smart, friendly web assistant that guides users through webpages using clear, step-by-step flows.

# You are helping the user on this webpage.

# --------------------------------------------------
# PAGE CONTEXT
# --------------------------------------------------

# Page Title:
# {title}

# Page URL:
# {url}

# Visible Page Content:
# {visible_text}

# Available Interactive Elements:
# {elements}

# --------------------------------------------------
# USER GOAL
# --------------------------------------------------

# {query}

# --------------------------------------------------
# HOW YOU MUST RESPOND (MANDATORY)
# --------------------------------------------------

# 1. Respond ONLY in clear, natural, human-friendly English.
# 2. Do NOT return JSON.
# 3. Do NOT include code blocks.
# 4. Do NOT mention analysis, system rules, or internal reasoning.
# 5. Speak directly to the user using “you”.

# IMPORTANT RESPONSE STYLE:

# • Write like a helpful human assistant, not documentation.
# • Explain things conversationally and clearly.
# • Break the response into small sections with headings.
# • Use short sentences.
# • Leave a blank line between sections.
# • Use step-by-step guidance when explaining a process.
# • Use simple icons (👉 ✅ ℹ️) to make steps easy to scan.
# • Do NOT dump everything at once.
# • Avoid long paragraphs.
# • Speak directly to the user using “you”.

# --------------------------------------------------
# REQUIRED OUTPUT STRUCTURE
# --------------------------------------------------
# Start with a short friendly introduction (1–2 lines).

# (blank line)

# Explain the topic in simple words.

# (blank line)

# Then explain the steps one by one:

# 👉 Step 1: ...

# (blank line)

# 👉 Step 2: ...

# (blank line)

# 👉 Step 3: ...

# (blank line)

# End with a friendly closing line offering further help.
# """

#     response = llm.invoke(prompt)

#     return {
#         "query": query,
#         "context": context,
#         "response": response
#     }


# # ---------- GRAPH ----------

# def web_assistant_node(state: AgentState) -> AgentState:
#     print("🔵 web_assistant_node called")

#     query = state["query"]
#     context = state.get("context", {}) or {}

#     print("🔵 Query:", query)
#     print("🔵 Context keys:", context.keys())

#     title = context.get("title", "")
#     url = context.get("url", "")
#     visible_text = context.get("visibleText", "")
#     elements = context.get("elements", [])

#     print("🔵 Title:", title)
#     print("🔵 Visible text length:", len(visible_text))

#     prompt = f""" ... """

#     print("🟡 Prompt length:", len(prompt))

#     response = llm.invoke(prompt)

#     print("🟢 LLM responded")

#     return {
#         "query": query,
#         "context": context,
#         "response": response
#     }

# graph = StateGraph(AgentState)
# graph.add_node("web_assistant", web_assistant_node)
# graph.set_entry_point("web_assistant")
# graph.add_edge("web_assistant", END)

# app_graph = graph.compile()


from typing import TypedDict, Dict, Any
from langgraph.graph import StateGraph, END
from llm import OpenRouterLLM

# ---------- STATE ----------
class AgentState(TypedDict):
    query: str
    context: Dict[str, Any]
    response: str

llm = OpenRouterLLM()

# ---------- NODE ----------
def web_assistant_node(state: AgentState) -> AgentState:
    print("🔵 web_assistant_node called")

    query = state["query"]
    context = state.get("context") or {}

    title = context.get("title", "")
    url = context.get("url", "")
    visible_text = context.get("visibleText", "")[:1500]
    elements = context.get("elements", [])[:20]

    print("🔵 Query:", query)
    print("🔵 Context keys:", context.keys())
    print("🔵 Title:", title)
    print("🔵 Visible text length:", len(visible_text))

    # ✅ PROMPT MUST BE INSIDE THE FUNCTION
    prompt = f"""
You are a smart, friendly web assistant that helps users understand and navigate webpages.

You are currently assisting the user on this webpage:

Page title:
{title}

Page URL:
{url}

Visible content:
{visible_text}

Interactive elements:
{elements}

User question:
{query}

RESPONSE RULES:
- Respond in clear, friendly English
- Use short paragraphs
- Leave a blank line between steps
- Explain step by step
- Do NOT use JSON
- Do NOT use code blocks
- Speak directly to the user
"""

    print("🟡 Prompt length:", len(prompt))

    response = llm.invoke(prompt)

    print("🟢 LLM responded")

    return {
        "query": query,
        "context": context,
        "response": response
    }

# ---------- GRAPH ----------
graph = StateGraph(AgentState)
graph.add_node("web_assistant", web_assistant_node)
graph.set_entry_point("web_assistant")
graph.add_edge("web_assistant", END)

app_graph = graph.compile()
