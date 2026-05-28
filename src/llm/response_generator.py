from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL_NAME = os.getenv("MODEL_NAME")


def expand_with_synonyms(question: str) -> str:
    synonym_prompt = f"""You are a query expansion assistant.
Given the question below, rewrite it by replacing or adding synonyms and related terms 
in parentheses next to key words. Keep it readable and concise.

Question: {question}

Expanded question (with synonyms):"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": synonym_prompt}]
    )

    return response.choices[0].message.content.strip()


def generate_answer(question: str, docs: list[str], use_synonyms: bool = True) -> str:
    context = "\n\n".join(docs)

    if use_synonyms:
        expanded_question = expand_with_synonyms(question)
        print(f"[Synonym Expansion]\nOriginal: {question}\nExpanded: {expanded_question}\n")
    else:
        expanded_question = question

    prompt = f"""Answer based only on the context below.

Context:
{context}

Question:
{expanded_question}

Answer:"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content