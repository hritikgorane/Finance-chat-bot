from sentence_transformers import SentenceTransformer
from pinecone import Pinecone, ServerlessSpec
from config import PINECONE_API_KEY, PINECONE_INDEX_NAME

model = SentenceTransformer("BAAI/bge-large-en-v1.5")

pc = Pinecone(api_key=PINECONE_API_KEY)

# Create index if not exists
if PINECONE_INDEX_NAME not in [i["name"] for i in pc.list_indexes()]:
    pc.create_index(
        name=PINECONE_INDEX_NAME,
        dimension=1024,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )

index = pc.Index(PINECONE_INDEX_NAME)


def store_embeddings(chunks, doc_id):

    vectors = []

    for i, chunk in enumerate(chunks):
        embedding = model.encode(chunk).tolist()

        vectors.append({
            "id": f"{doc_id}_{i}",
            "values": embedding,
            "metadata": {
                "text": chunk,
                "doc_id": doc_id
            }
        })

    index.upsert(vectors=vectors)