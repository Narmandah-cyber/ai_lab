"""
F.CSM303 – Лабораторийн ажил №4
Киноны өгөгдлийн сан дээр шийдвэрийн мод ашиглан
шийдвэрийн зангилааг тооцоолох жишээ.

Алхамууд:
 1. IMDb киноны өгөгдлийг pandas-аар унших
 2. Өгөгдөл цэвэрлэх, шинж чанар бэлтгэх
 3. 'амжилттай кино' (IMDB үнэлгээ > 7) гэсэн зорилтот хувьсагч үүсгэх
 4. Өгөгдлийг 80:20 харьцаатай train/test болгон хуваах
 5. DecisionTreeClassifier (criterion="entropy") сургах
 6. Root шийдвэрийн зангилааны Entropy, Information Gain-ыг гараар тооцоолох
 7. Модыг дүрслэх

Томъёонууд:
  Entropy:
      H(S) = - Σ p_i * log2(p_i)

  Information Gain:
      IG(S, A) = H(S)
                 - Σ_v ( |S_v| / |S| ) * H(S_v)
  энд A – шинж чанар, v – тухайн шинж чанарын боломжит утгууд.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import accuracy_score, classification_report


# ---------- 1. Өгөгдлийг ачаалах ----------

# Kaggle-аас татсан CSV файлынхаа нэрийг энд оруулна уу.
CSV_PATH = "IMDB-Movie-Data.csv"   # жишээ нэр, өөр байвал сольж өг

df = pd.read_csv(CSV_PATH)

print("==== Бүх баганууд ====")
print(df.columns.tolist())


def pick_column(possible_names):
    """Өгөгдсөн нэрнүүдээс dataframe дотор байгаа баганын нэрийг сонгоно."""
    for name in possible_names:
        if name in df.columns:
            return name
    raise KeyError(f"Эдгээр нэрнүүдээс нэгийг нь олсонгүй: {possible_names}")


# Киноны төрөл (жанр), төсөв, орлого, IMDB үнэлгээ багануудыг хайж сонгоно
GENRE_COL = pick_column(["Genre", "genre", "genres"])
BUDGET_COL = pick_column(["Budget", "Revenue (Millions)", "Budget (Millions)", "budget_million"])
REVENUE_COL = pick_column(
    ["Revenue", "revenue", "BoxOffice", "Revenue (Millions)", "gross"]
)
RATING_COL = pick_column(["IMDB_Rating", "IMDB Rating", "Rating", "imdbRating"])

movies = df[[GENRE_COL, BUDGET_COL, REVENUE_COL, RATING_COL]].copy()

movies.columns = ["Genre", "Budget", "Revenue", "IMDB_Rating"]
print("\nАшиглах баганууд:", movies.columns.tolist())

# ---------- 2. Өгөгдөл боловсруулах ----------

# Жанрыг энгийн болгохын тулд эхний жанрыг нь авна (Action, Drama, ...)
movies["Genre"] = (
    movies["Genre"]
    .astype(str)
    .str.split(",")
    .str[0]
    .str.strip()
)

# Тоон багануудыг numeric болгоно, хөрвөхгүй мөрүүдийг NaN болгоно
for col in ["Budget", "Revenue", "IMDB_Rating"]:
    movies[col] = (
        movies[col]
        .astype(str)
        .str.replace(",", "")
        .str.replace("$", "")
        .str.replace(" ", "")
    )
    movies[col] = pd.to_numeric(movies[col], errors="coerce")

# Хоосон утгатай мөрүүдийг хасна
movies = movies.dropna(subset=["Genre", "Budget", "Revenue", "IMDB_Rating"])

# ---------- 3. Зорилтот хувьсагч (y) тодорхойлох ----------

# IMDB үнэлгээ > 7 байвал амжилттай (1), эсрэг тохиолдолд 0
movies["Success"] = (movies["IMDB_Rating"] > 7.0).astype(int)

print("\nАмжилттай / амжилтгүй киноны тоо:")
print(movies["Success"].value_counts())

# ---------- 4. Ангилсан өгөгдлийг кодлох ----------

from sklearn.preprocessing import LabelEncoder

genre_le = LabelEncoder()
movies["GenreCode"] = genre_le.fit_transform(movies["Genre"])

feature_cols = ["GenreCode", "Budget", "Revenue", "IMDB_Rating"]
X = movies[feature_cols].values
y = movies["Success"].values

# 80 : 20 train / test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ---------- 5. Шийдвэрийн мод сургах ----------

clf = DecisionTreeClassifier(
    criterion="entropy", max_depth=4, random_state=42
)
clf.fit(X_train, y_train)

y_pred = clf.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"\nTest accuracy: {acc:.4f}")
print("\nClassification report:")
print(classification_report(y_test, y_pred, target_names=["Unsuccessful", "Successful"]))

# ---------- 6. Entropy, Information Gain тооцоолох ----------

def entropy(labels: np.ndarray) -> float:
    """0/1 ангиллын энтропи."""
    counts = np.bincount(labels, minlength=2)
    probs = counts / len(labels)
    probs = probs[probs > 0]
    return -np.sum(probs * np.log2(probs))


def information_gain(parent, left_child, right_child) -> float:
    """Information Gain IG(S, A)."""
    H_parent = entropy(parent)
    n = len(parent)
    H_children = (len(left_child) / n) * entropy(left_child) + (
        len(right_child) / n
    ) * entropy(right_child)
    return H_parent - H_children


tree_ = clf.tree_

root_feature_index = tree_.feature[0]
root_threshold = tree_.threshold[0]

root_feature_name = feature_cols[root_feature_index]

# root зангилааны зүүн/баруун салбар дахь y утгууд
feature_column = X_train[:, root_feature_index]
left_mask = feature_column <= root_threshold
right_mask = feature_column > root_threshold

y_left = y_train[left_mask]
y_right = y_train[right_mask]

H_parent = entropy(y_train)
H_left = entropy(y_left)
H_right = entropy(y_right)
IG_root = information_gain(y_train, y_left, y_right)

print("\n===== Root шийдвэрийн зангилааны шинжилгээ =====")
print(f"Root split feature : {root_feature_name}")
print(f"Threshold          : {root_threshold:.4f}")
print(f"H(parent)          : {H_parent:.4f}")
print(f"H(left child)      : {H_left:.4f}")
print(f"H(right child)     : {H_right:.4f}")
print(f"Information Gain   : {IG_root:.4f}")
print("Left size / Right size:", len(y_left), len(y_right))

# ---------- 7. Шийдвэрийн модыг дүрслэх ----------

plt.figure(figsize=(18, 8))
plot_tree(
    clf,
    feature_names=feature_cols,
    class_names=["Unsuccessful", "Successful"],
    filled=True,
    rounded=True,
    max_depth=4,
)
plt.title("Decision Tree for Movie Success (IMDB > 7)")
plt.tight_layout()
plt.show()
