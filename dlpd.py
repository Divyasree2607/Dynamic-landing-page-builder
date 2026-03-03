# ==========================================================
# AGENTIC DYNAMIC LANDING PAGE BUILDER
# Based on Dynamic Landing Page Builder Documentation
# ==========================================================

import streamlit as st
import os
import json
from datetime import datetime
from typing import TypedDict, List, Optional, Any

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, END

# ==========================================================
# 1️⃣ APP CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Agentic Dynamic Landing Page Builder",
    page_icon="🚀",
    layout="wide"
)

DATA_FILE = "landing_pages.json"

# ==========================================================
# 2️⃣ INTRODUCTION (From Document)
# ==========================================================

st.title("🚀 Dynamic Landing Page Builder")

st.markdown("""
A Dynamic Landing Page Builder allows creating pages
whose content changes automatically based on:

• URL parameters  
• Campaign source  
• Location  
• Device type  
• User segment  

Unlike static pages, dynamic pages personalize:
Headline, Images, Offers, CTA buttons, Forms.
""")

# ==========================================================
# 3️⃣ PAGE STORAGE (JSON)
# ==========================================================

if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        pages = json.load(f)
else:
    pages = {}

# ==========================================================
# 4️⃣ PAGE BUILDER UI (Step 3 + Step 4)
# ==========================================================

st.subheader("🧱 Step 3 — Create Page Components")

header_text = st.text_input("Header Block")
description_text = st.text_area("Text Block")
image_url = st.text_input("Image URL")
button_text = st.text_input("Button Block")
include_form = st.checkbox("Include Form Block")

# ==========================================================
# 5️⃣ DYNAMIC RULE ENGINE (Step 6)
# ==========================================================

st.subheader("⚙️ Step 6 — Dynamic Rules")

course_param = st.selectbox("Simulate URL Parameter: course",
                            ["none", "python", "ai"])

dynamic_header = header_text

if course_param == "python":
    dynamic_header = "Learn Python Programming Today!"
elif course_param == "ai":
    dynamic_header = "Master Artificial Intelligence!"

# ==========================================================
# 6️⃣ PREVIEW MODE (Step 7)
# ==========================================================

st.subheader("👁️ Step 7 — Preview Mode")

preview_html = f"""
<h1>{dynamic_header}</h1>
<p>{description_text}</p>
"""

if image_url:
    preview_html += f"<img src='{image_url}' width='300'>"

preview_html += f"<br><button>{button_text}</button>"

if include_form:
    preview_html += """
    <form>
        <input placeholder='Enter Email'>
        <button>Submit</button>
    </form>
    """

st.markdown(preview_html, unsafe_allow_html=True)

# ==========================================================
# 7️⃣ SAVE PAGE (Step 5 — JSON Storage)
# ==========================================================

if st.button("💾 Save Page"):
    pages["landing_page"] = {
        "header": header_text,
        "description": description_text,
        "image": image_url,
        "button": button_text,
        "form": include_form,
        "created_at": str(datetime.now())
    }

    with open(DATA_FILE, "w") as f:
        json.dump(pages, f, indent=4)

    st.success("Page Saved Successfully!")

# ==========================================================
# 8️⃣ AGENTIC WORKFLOW (Roles From Document)
# ==========================================================

st.subheader("🤖 Agentic System Execution")

api_key = st.text_input("Enter Gemini API Key", type="password")

# Predefined Agents (from documentation)

AGENTS = [
    {
        "Role": "Frontend Developer",
        "Instructions": """
        Build UI components: header, text, image, button, form.
        Ensure responsive layout.
        Add live preview capability.
        """
    },
    {
        "Role": "Backend Developer",
        "Instructions": """
        Store page structure as JSON.
        Implement dynamic rule engine.
        Manage publishing and data storage.
        """
    },
    {
        "Role": "UI/UX Designer",
        "Instructions": """
        Improve usability.
        Ensure mobile friendliness.
        Design clean template layout.
        """
    },
    {
        "Role": "Marketing Specialist",
        "Instructions": """
        Define personalization rules.
        Write engaging headlines.
        Plan A/B testing.
        """
    },
    {
        "Role": "QA Tester",
        "Instructions": """
        Test rendering.
        Validate dynamic rules.
        Check forms and responsiveness.
        """
    }
]

class AgentState(TypedDict):
    messages: List[Any]
    next_agent: str

def get_llm(key):
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0,
        google_api_key=key,
        convert_system_message_to_human=True
    )

def supervisor_node(state, config):
    llm = get_llm(config["api_key"])

    agent_names = [a["Role"] for a in AGENTS]

    system_prompt = f"""
    You are Supervisor managing:
    {', '.join(agent_names)}.

    Route task step-by-step according to:
    Planning → Design → Build → Rules → Testing → Optimization.
    Reply FINISH when complete.
    """

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("placeholder", "{messages}")
    ])

    chain = prompt | llm
    result = chain.invoke({"messages": state["messages"]})

    return {"next_agent": result.content.strip()}

def create_worker(role, instructions):
    def worker(state, config):
        llm = get_llm(config["api_key"])

        prompt = ChatPromptTemplate.from_messages([
            ("system", instructions),
            ("placeholder", "{messages}")
        ])

        chain = prompt | llm
        result = chain.invoke({"messages": state["messages"]})

        return {"messages": [result]}
    return worker

def build_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("Supervisor", supervisor_node)

    for agent in AGENTS:
        workflow.add_node(agent["Role"],
                          create_worker(agent["Role"], agent["Instructions"]))

    workflow.set_entry_point("Supervisor")

    mapping = {a["Role"]: a["Role"] for a in AGENTS}
    mapping["FINISH"] = END

    workflow.add_conditional_edges(
        "Supervisor",
        lambda x: x["next_agent"],
        mapping
    )

    for agent in AGENTS:
        workflow.add_edge(agent["Role"], "Supervisor")

    return workflow.compile()

if st.button("Run Agent Workflow"):
    if not api_key:
        st.error("Enter API Key")
    else:
        graph = build_graph()
        initial_state = {
            "messages": [HumanMessage(content="Build and optimize dynamic landing page")],
            "next_agent": "Supervisor"
        }

        config = {"api_key": api_key}

        for event in graph.stream(initial_state, config=config):
            for node, state in event.items():
                if "messages" in state:
                    st.write(f"### {node}")
                    st.write(state["messages"][-1].content)
