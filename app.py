from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# Load FAQ dataset
faq_data = pd.read_csv("faq.csv")

# Clean data
faq_data["question"] = faq_data["question"].astype(str)

# Convert questions to list
questions = faq_data["question"].tolist()

# TF-IDF Vectorizer
vectorizer = TfidfVectorizer()

# Create vectors for FAQ questions
question_vectors = vectorizer.fit_transform(questions)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    user_message = request.json.get("message", "").strip().lower()

    if not user_message:
        return jsonify({
            "answer": "Please ask a question.",
            "category": "N/A",
            "confidence": 0,
            "related_questions": []
        })

    # Convert user question to vector
    user_vector = vectorizer.transform([user_message])

    # Calculate similarity
    similarities = cosine_similarity(
        user_vector,
        question_vectors
    )[0]

    # Best matching FAQ
    best_index = np.argmax(similarities)
    best_score = float(similarities[best_index])

    confidence = round(best_score * 100, 2)

    # Low confidence fallback
    if confidence < 20:
        return jsonify({
            "answer": "I couldn't fully understand your question. Please try asking in a different way.",
            "category": "Unknown",
            "confidence": confidence,
            "related_questions": []
        })

    answer = faq_data.iloc[best_index]["answer"]
    category = faq_data.iloc[best_index]["category"]

    # Related questions
    top_indexes = similarities.argsort()[-4:-1][::-1]

    related_questions = [
        faq_data.iloc[i]["question"]
        for i in top_indexes
    ]

    return jsonify({
        "answer": answer,
        "category": category,
        "confidence": confidence,
        "related_questions": related_questions
    })


if __name__ == "__main__":
    app.run(debug=True)