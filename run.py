from app.services.ingestion import load_file, chunk_documents
from app.rag.vectorestore import add_documents
from pathlib import Path

docs = load_file(Path("data/company_it_handbook.md"))
chunks = chunk_documents(docs)

add_documents(chunks)

