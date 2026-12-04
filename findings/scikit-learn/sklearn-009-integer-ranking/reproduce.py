"""An integer score should rank labels in their numerical order."""
import numpy as np
import sklearn
from sklearn.metrics import dcg_score, ndcg_score
from sklearn.metrics import label_ranking_average_precision_score as lrap


def show(scores, gains, relevant, expected):
    actual = (dcg_score([gains], scores, k=1),
              ndcg_score([gains], scores, k=1),
              lrap([relevant], scores))
    print(scores.dtype.name, scores.tolist(), "DCG@1, NDCG@1, LRAP",
          tuple(float(x) for x in actual), "expected", expected)


print("scikit-learn", sklearn.__version__, "NumPy", np.__version__)
for dtype, levels in [(np.uint8, [0, 1, 2]), (np.int8, [-128, 0, 1]),
                      (np.float64, [0, 1, 2])]:
    show(np.array([levels], dtype=dtype), [0, 1, 2], [0, 0, 1], (2, 1, 1))

for dtype in (np.uint8, np.int8, np.int64, np.uint64):
    info = np.iinfo(dtype)
    show(np.array([[info.min, info.max - 1, info.max, info.max]], dtype=dtype),
         [0, 1, 2, 4], [0, 0, 1, 0], (3, 0.75, 0.5))
