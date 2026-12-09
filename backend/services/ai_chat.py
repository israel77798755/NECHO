
import os
import json

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import MemorySaver

from backend.schemas import CareerRoadmapResponse
from backend.services.rag import get_relevant_context


# Load environment variables
load_dotenv()

# Read the Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is not configured.")


# Initialize the Gemini model
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GEMINI_API_KEY,
    max_retries=2,
    timeout=60
)


# Define the chatbot node
def chatbot(state: MessagesState):
    response = model.invoke(state["messages"])

    return {
        "messages": [response]
    }


# Create the LangGraph workflow
workflow = StateGraph(MessagesState)

workflow.add_node("chatbot", chatbot)

workflow.add_edge(START, "chatbot")
workflow.add_edge("chatbot", END)


# Create conversation memory
memory = MemorySaver()


# Compile the workflow
chat_app = workflow.compile(
    checkpointer=memory
)


def extract_response_text(content) -> str:
    """Extract text from Gemini's response content."""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = [
            block["text"]
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
            and isinstance(block.get("text"), str)
        ]

        return "\n".join(text_parts)

    raise RuntimeError(
        "Gemini returned an unsupported response format."
    )


def get_ai_response(
    message: str,
    conversation_id: str,
    student_context: str | None = None
) -> str:
    """Generate a personalized AI response using RAG and conversation memory."""

    config = {
        "configurable": {
            "thread_id": conversation_id
        }
    }

    messages = []

    # Retrieve relevant knowledge from the NECHO knowledge base.
    rag_context = get_relevant_context(
        query=message,
        k=4
    )

    rag_system_message = SystemMessage(
        content=(
            "You are NECHO, an AI-powered technology career mentor.\n\n"
            "Use the retrieved knowledge below when it is relevant "
            "to the student's question.\n"
            "Prioritize relevant knowledge-base information for "
            "technology career and learning-roadmap questions.\n"
            "Do not invent facts or claim that a source says "
            "something it does not say.\n"
            "If the retrieved information is insufficient, "
            "be honest and use your general knowledge carefully.\n\n"
            f"Retrieved knowledge:\n{rag_context}"
        )
    )

    messages.append(rag_system_message)

    # Add student profile information when available.
    if student_context:
        student_system_message = SystemMessage(
            content=(
                "Use the following student profile to personalize "
                "your advice:\n\n"
                f"{student_context}\n\n"
                "Consider the student's academic background "
                "and career goals when giving guidance. "
                "Do not invent information that is not "
                "provided in the profile."
            )
        )

        messages.append(student_system_message)

    # Add the student's current question.
    messages.append(
        HumanMessage(content=message)
    )

    # Invoke LangGraph while preserving conversation memory.
    result = chat_app.invoke(
        {"messages": messages},
        config=config
    )

    ai_response = result["messages"][-1]

    return extract_response_text(
        ai_response.content
    )


def generate_career_roadmap(
    career_goal: str,
    current_level: str,
    student_context: str | None = None
) -> CareerRoadmapResponse:
    """Generate a personalized career roadmap using RAG."""

    # Retrieve knowledge related to the requested career.
    rag_context = get_relevant_context(
        query=(
            f"Learning roadmap and required skills for "
            f"{career_goal}. Current level: {current_level}"
        ),
        k=5
    )

    prompt = f"""
    You are NECHO, a professional technology career advisor.

    Create a detailed and practical career roadmap.

    Career goal: {career_goal}
    Current level: {current_level}

    Student information:
    {student_context or "No additional student information provided."}

    Use the following retrieved knowledge-base information
    when it is relevant to the requested career.

    Retrieved knowledge:
    {rag_context}

    Instructions:
    - Use relevant retrieved information to guide the roadmap.
    - Do not copy irrelevant material.
    - Do not invent claims about the retrieved sources.
    - Create a progressive roadmap suitable for the student's level.
    - Include practical projects at appropriate stages.
    - Provide realistic estimated durations.

    Return ONLY valid JSON using this exact structure:

    {{
        "career_goal": "Target career",
        "current_level": "Current level",
        "total_duration": "Estimated duration",
        "stages": [
            {{
                "title": "Stage title",
                "description": "What the student will learn",
                "topics": ["Topic 1", "Topic 2"],
                "projects": ["Project 1", "Project 2"],
                "estimated_duration": "4 weeks"
            }}
        ]
    }}
    """

    # Ask Gemini to generate the roadmap.
    response = model.invoke(prompt)

    content = extract_response_text(
        response.content
    )

    content = content.strip()

    # Remove Markdown code fences if Gemini includes them.
    if content.startswith("```"):
        lines = content.splitlines()

        if lines[-1].strip() == "```":
            content = "\n".join(lines[1:-1]).strip()

    # Convert JSON text into a Python dictionary.
    try:
        roadmap_data = json.loads(content)

    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "Gemini returned invalid JSON for the roadmap."
        ) from exc

    # Validate the generated roadmap using Pydantic.
    return CareerRoadmapResponse.model_validate(
        roadmap_data
    )
