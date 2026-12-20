"""Chunk, embed and search the pages. Heavy libraries load only when an Index is built."""
import hashlib
from pathlib import Path

from .core import CHUNK_OVERLAP, CHUNK_SIZE, EMBED_MODEL_NAME, load_jsonl, row_to_text


class Index:
    """Same chunking, embedding model and Chroma search as the app."""

    def __init__(self, data_file, embedder=None):
        import chromadb
        from langchain_text_splitters import RecursiveCharacterTextSplitter

        if embedder is None:
            from sentence_transformers import SentenceTransformer

            embedder = SentenceTransformer(EMBED_MODEL_NAME)
        self.embedder = embedder
        path = Path(data_file)
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        documents, metadatas, ids = [], [], []
        for row in load_jsonl(path):
            text, metadata = row_to_text(row)
            for chunk in splitter.split_text(text):
                documents.append(chunk)
                metadatas.append(metadata)
                ids.append(f"doc_{len(ids)}")
        name = "nftify_" + hashlib.md5(str(path.resolve()).encode()).hexdigest()[:12]
        self.collection = chromadb.Client().create_collection(name=name)
        self.collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=self.embedder.encode(documents, show_progress_bar=False).tolist(),
        )
        self.chunk_count = len(documents)

    def retrieve(self, query, n_results=5):
        vector = self.embedder.encode([query], show_progress_bar=False).tolist()[0]
        return self.collection.query(query_embeddings=[vector], n_results=n_results)
