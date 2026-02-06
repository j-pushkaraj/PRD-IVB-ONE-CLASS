import numpy as np
from sklearn.neighbors import NearestNeighbors
import warnings

# Suppress other warnings to make the target one clear
warnings.filterwarnings("ignore")

def test_leak():
    print("Simulating NearestNeighbors usage...")
    # Create some dummy data
    X = np.random.rand(100, 50)
    
    # Initialize NearestNeighbors with n_jobs=-1 (parallel) which often causes the leak on Mac
    nn = NearestNeighbors(n_neighbors=3, algorithm='kd_tree', metric='euclidean', n_jobs=-1)
    nn.fit(X)
    
    # Do a query
    distances, _ = nn.kneighbors(X[:5])
    print("Done. Exiting now. Watch for resource_tracker warning below.")

if __name__ == "__main__":
    test_leak()
