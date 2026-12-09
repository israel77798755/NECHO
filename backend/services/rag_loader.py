
from pathlib import Path
import re

from bs4 import BeautifulSoup
from langchain_core.documents import Document


# Find the root directory of the NECHO project.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Locate the HTML knowledge-base file.
ROADMAP_FILE = (
    PROJECT_ROOT
    / "knowledge_base"
    / "roadmap"
    / "developer_roadmaps_learning.html"
)


def create_roadmap_id(title: str) -> str:
    """Convert a roadmap title into a simple identifier."""
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def load_roadmap_documents() -> list[Document]:
    """Extract individual roadmap cards as LangChain Documents."""

    if not ROADMAP_FILE.exists():
        raise FileNotFoundError(
            f"Roadmap file not found: {ROADMAP_FILE}"
        )

    html_content = ROADMAP_FILE.read_text(encoding="utf-8")
    soup = BeautifulSoup(html_content, "html.parser")

    documents = []

    # Each section represents a roadmap category.
    categories = soup.select("section.group")

    for category_section in categories:
        category_heading = category_section.find("h2")

        if category_heading is None:
            continue

        category = category_heading.get_text(strip=True)

        # Each article represents one individual roadmap.
        roadmap_cards = category_section.select("article.card")

        for card in roadmap_cards:
            title_heading = card.find("h3")

            if title_heading is None:
                continue

            title = title_heading.get_text(strip=True)

            # Remove interface elements that are not learning content.
            for element in card.select("label, input, summary"):
                element.decompose()

            roadmap_text = card.get_text(
                separator="\n",
                strip=True
            )

            page_content = (
                f"Roadmap: {title}\n"
                f"Category: {category}\n\n"
                f"{roadmap_text}"
            )

            document = Document(
                page_content=page_content,
                metadata={
                    "title": title,
                    "category": category,
                    "roadmap_id": create_roadmap_id(title),
                    "source": "knowledge_base/roadmap/"
                              "developer_roadmaps_learning.html",
                }
            )

            documents.append(document)

    if not documents:
        raise ValueError(
            "No roadmap documents were extracted from the HTML file."
        )

    return documents
