import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import MemorySaver

from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Student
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
# Load environment variables
load_dotenv()


# Read the Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# Check whether the API key exists
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is not configured.")


# Initialize the Gemini model
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GEMINI_API_KEY,
    max_retries=2,
    timeout=60
)

def get_ai_response(
    message: str,
    conversation_id: str,
    student_context: str | None = None
) -> str:

    config = {
        "configurable": {
            "thread_id": conversation_id
        }
    }

    messages = []

    if student_context:
        system_message = SystemMessage(
            content=(
                "You are NECHO, a personalized technology "
                "career guidance assistant.\n"
                "Use the following student profile to "
                "personalize your advice:\n\n"
                f"{student_context}\n\n"
                "Consider the student's academic background "
                "and career goals when giving guidance. "
                "Do not invent information that is not "
                "provided in the profile."
            )
        )

        messages.append(system_message)

    messages.append(HumanMessage(content=message))

    result = chat_app.invoke(
        {"messages": messages},
        config=config
    )

    ai_response = result["messages"][-1]
    content = ai_response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = [
            block["text"] for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
            and isinstance(block.get("text"), str)
        ]

        return "\n".join(text_parts)

    raise RuntimeError(
        "Gemini returned an unsupported response format."
    )
