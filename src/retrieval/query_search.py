from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from config import PINECONE_API_KEY, PINECONE_INDEX_NAME

# Load embedding model
model = SentenceTransformer("BAAI/bge-large-en-v1.5")

# Init Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX_NAME)


def search_docs(query: str, doc_id: str, top_k: int = 10):
    """
    Search Pinecone and return filtered documents
    """

    query_embedding = model.encode(query).tolist()

    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
        filter={"doc_id": doc_id}
    )

    docs_with_scores = [
        (match["metadata"]["text"], match["score"])
        for match in results["matches"]
    ]

    # 🔥 Filter weak matches
    filtered_docs = [text for text, score in docs_with_scores if score >= 0.45]

    # Fallback if nothing survives
    if not filtered_docs:
        filtered_docs = [text for text, _ in docs_with_scores[:5]]

    return filtered_docs 

