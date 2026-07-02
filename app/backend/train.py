#!/usr/bin/env python
"""
Train the ML pipeline for customer churn prediction.
This script should be run from the backend directory.
"""
import sys
import os
from pathlib import Path
import shutil

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from ml.pipeline import train_all

def prepare_data():
    """Prepare data directory and copy dataset"""
    backend_dir = Path(__file__).parent
    data_dir = backend_dir / "data"
    models_dir = backend_dir / "models"
    
    # Create directories
    data_dir.mkdir(exist_ok=True)
    models_dir.mkdir(exist_ok=True)
    
    # Look for churn.csv
    churn_csv_paths = [
        backend_dir.parent.parent / "churn.csv",  # ../../../churn.csv
        backend_dir.parent.parent / "app" / "churn.csv",  # ../../../app/churn.csv
        backend_dir / "data" / "telco_churn.csv",  # already in place
    ]
    
    target_path = data_dir / "telco_churn.csv"
    
    # If target doesn't exist, look for source
    if not target_path.exists():
        for source_path in churn_csv_paths:
            if source_path.exists() and source_path.suffix == '.csv':
                print(f"Found churn data at: {source_path}")
                shutil.copy(source_path, target_path)
                print(f"Copied to: {target_path}")
                return True
        
        print("Error: Could not find churn.csv in expected locations:")
        for path in churn_csv_paths:
            print(f"  - {path}")
        return False
    
    return True

def main():
    print("=" * 60)
    print("Customer Churn Prediction - Model Training")
    print("=" * 60)
    
    # Prepare data
    print("\n[1/2] Preparing data...")
    if not prepare_data():
        print("Failed to prepare data. Exiting.")
        return 1
    
    # Train models
    print("\n[2/2] Training models...")
    try:
        train_all()
        print("\nTraining completed successfully!")
        print("Models saved to: app/backend/models/")
        print("Artifacts saved to: app/backend/models/artifacts.json")
        return 0
    except Exception as e:
        print(f"\nTraining failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
