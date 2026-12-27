import mysql.connector
import json
import ollama

from sentence_transformers import SentenceTransformer

OLLAMA_HOST = "http://127.0.0.1:11434"
OLLAMA_MODEL = "deepseek-llm:latest"

llm_agent = ollama.Client(host=OLLAMA_HOST)

# 1. Membuat instance untuk embedder (dimensi BAAI/bge-m3 = 1024)
model = SentenceTransformer("BAAI/bge-m3")

# 2. Koneksi ke TiDB Cloud
database = mysql.connector.connect(
    host="gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
    port=4000,
    user="2bQFbTXKsvq79hh.root",
    password="yQ8veyRJFbmALasV",
    database="RAG",
    ssl_ca=r"C:\programming\rag\isrgrootx1.pem",
    ssl_verify_cert=True,
    ssl_verify_identity=True,
)

curr = database.cursor()

def search_document(database, query, k_top=5):
    result = [] #menampung hasil dari database.

    query_embedding_list = model.encode(query).tolist()
    query_embedding_str = json.dumps(query_embedding_list)

    curr = database.cursor() #untuk eksekusi database sebelum mulai digunakan.

    sql_query = f"""
                    SELECT text, vec_cosine_distance(embedding,%s) AS distance
                    FROM documents
                    ORDER BY distance ASC
                    LIMIT {k_top}
                """
    curr.execute(sql_query, (query_embedding_str,))
    search_results = curr.fetchall()
    database.commit()
    curr.close()
    print(search_results)
    return search_results

if __name__ == "__main__":
    while True:
        user_query = input("Masukkan pertanyaan: ")
        search_document(database, user_query)

        if user_query.lower() in ['exit', 'quit', 'q']:
            print("Closing Chatbot ...")
            break

def retrieved_information():
    retrieve_doc=search_document(database, query_text)
