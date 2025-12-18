import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_blobs


X, y = make_blobs(n_samples=500, n_features=2, centers=3, random_state=23)


k = 3
np.random.seed(23)


clusters = {}
for idx in range(k):
    center = 2 * (2 * np.random.random((X.shape[1],)) - 1)
    clusters[idx] = {'center': center, 'points': []}


def distance(a, b):
    return np.sqrt(np.sum((a - b) ** 2))

def assign_clusters(X, clusters):
    for i in clusters:
        clusters[i]['points'] = []
    for idx in range(X.shape[0]):
        dist = []
        curr_x = X[idx]
        for i in range(k):
            dis = distance(curr_x, clusters[i]['center'])
            dist.append(dis)
        curr_cluster = np.argmin(dist)
        clusters[curr_cluster]['points'].append(curr_x)
    return clusters

def update_clusters(clusters):
    for i in range(k):
        points = np.array(clusters[i]['points'])
        if len(points) > 0:
            new_center = points.mean(axis=0)
            clusters[i]['center'] = new_center
    return clusters

def pred_cluster(X, clusters):
    pred = []
    for i in range(X.shape[0]):
        dist = []
        for j in range(k):
            dist.append(distance(X[i], clusters[j]['center']))
        pred.append(np.argmin(dist))
    return np.array(pred)


for epoch in range(10):
    clusters = assign_clusters(X, clusters)
    clusters = update_clusters(clusters)


pred = pred_cluster(X, clusters)

plt.figure(figsize=(6, 5))
plt.scatter(X[:, 0], X[:, 1], c=pred, cmap='viridis', alpha=0.6)
for i in clusters:
    center = clusters[i]['center']
    plt.scatter(center[0], center[1], marker='^', c='red', s=150)
plt.title("Final K-Means graph")
plt.grid(True)
plt.show()
