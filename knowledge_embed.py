import json
import pandas as pd
import mysql.connector
from sentence_transformers import SentenceTransformer

# 1. Membuat instance untuk embedder (dimensi BAAI/bge-m3 = 1024)
model = SentenceTransformer("BAAI/bge-m3")

# 2. Koneksi ke TiDB Cloud
connection = mysql.connector.connect(
    host="gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
    port=4000,
    user="2bQFbTXKsvq79hh.root",
    password="yQ8veyRJFbmALasV",
    database="RAG",
    ssl_ca=r"C:\programming\rag\isrgrootx1.pem",
    ssl_verify_cert=True,
    ssl_verify_identity=True,
)

curr = connection.cursor()

# 3. Baca data knowledge dan bersihkan nilai kosong (NaN)
df = pd.read_csv("knowledge_base_rag.csv").fillna("")

sql_query = "INSERT INTO documents (text, embedding) VALUES (%s, %s)"

try:
    for index, row in df.iterrows():
        text = f"{row['kategori']} {row['judul']} {row['konten']}".strip()

        if not text:
            print(f"data index-{index} dilewati (teks kosong)")
            continue

        try:
            # Encoding: ubah teks menjadi vector embedding
            embedding_list = model.encode(text, normalize_embeddings=True).tolist()
            embedding_str = json.dumps(embedding_list)

            curr.execute(sql_query, (text, embedding_str))
            print(f"data index-{index} berhasil ditambah")
        except Exception as e:
            print(f"error pada index-{index}: {e}")
            print(f"data index-{index} gagal ditambah")

    # Commit semua perubahan setelah loop selesai
    connection.commit()
    print("Semua data yang berhasil sudah di-commit ke database.")
finally:
    curr.close()
    connection.close()
    print("Koneksi database ditutup.")