# model_utils.py
import json
import os
import re
import jieba
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from joblib import dump, load

INTENTS_PATH = os.path.join("data", "intents.json")
MODEL_PATH = "models/chatbot_pipeline.joblib"

def load_intents(path=INTENTS_PATH):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def tokenize(text):
    # jieba cut and join with spaces for sklearn
    return " ".join(jieba.lcut(text))

def build_dataset(intents):
    X = []
    y = []
    tag2responses = {}
    for intent in intents["intents"]:
        tag = intent["tag"]
        tag2responses[tag] = intent.get("responses", [])
        for ex in intent.get("examples", []):
            X.append(tokenize(ex))
            y.append(tag)
    return X, y, tag2responses

def train_and_save(model_path=MODEL_PATH):
    intents = load_intents()
    X, y, tag2responses = build_dataset(intents)
    # simple TF-IDF + Logistic regression pipeline
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1,2), max_features=5000)),
        ("clf", LogisticRegression(max_iter=1000))
    ])
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, random_state=42)
    pipeline.fit(X_train, y_train)
    acc = pipeline.score(X_test, y_test)
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    dump({
        "pipeline": pipeline,
        "tag2responses": tag2responses,
        "intents": intents
    }, model_path)
    print(f"模型训练完成，测试集准确率：{acc:.3f}, 模型已保存到 {model_path}")
    return acc

def load_model(model_path=MODEL_PATH):
    if not os.path.exists(model_path):
        raise FileNotFoundError("模型文件不存在，请先运行 train.py 进行训练。")
    data = load(model_path)
    return data["pipeline"], data["tag2responses"], data["intents"]

# 简单实体抽取演示：数字、订单号、日期、设备型号
def extract_entities(text):
    entities = {}
    # 订单号 (简单假设字母数字组合长度>=6)
    m = re.search(r"([A-Za-z0-9\-]{6,})", text)
    if m:
        entities["order_number"] = m.group(1)
    # 数量
    m = re.search(r"(\d+)\s*(台|件|个|pcs|pcs\.)", text)
    if m:
        entities["quantity"] = int(m.group(1))
    # 金额 (带元)
    m = re.search(r"(\d+\.?\d*)\s*元", text)
    if m:
        entities["amount"] = float(m.group(1))
    # 日期 YYYY-MM-DD
    m = re.search(r"(\d{4}-\d{1,2}-\d{1,2})", text)
    if m:
        entities["date"] = m.group(1)
    # 关键词：wifi, 蓝牙, 屏幕, 电池 等
    for kw in ["wifi", "蓝牙", "屏幕", "电池", "开机", "充电"]:
        if kw in text:
            entities.setdefault("topics", []).append(kw)
    return entities

def predict(pipeline, text, threshold=0.6):
    txt = tokenize(text)
    probs = pipeline.predict_proba([txt])[0]
    idx = np.argmax(probs)
    tag = pipeline.classes_[idx]
    score = float(probs[idx])
    return tag, score
