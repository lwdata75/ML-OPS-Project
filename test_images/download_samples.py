"""
Download Sample Test Images for Plant Classification Demo
This script downloads a few sample images from the web for testing.
"""

import os
import requests
from pathlib import Path

# Create directories
BASE_DIR = Path(__file__).parent
DANDELION_DIR = BASE_DIR / "dandelion"
GRASS_DIR = BASE_DIR / "grass"

DANDELION_DIR.mkdir(exist_ok=True)
GRASS_DIR.mkdir(exist_ok=True)

# Sample URLs (free to use images)
# Note: These are placeholder URLs. Replace with actual image URLs or use the data pipeline
SAMPLE_IMAGES = {
    "dandelion": [
        # Add actual dandelion image URLs here
        # Example: "https://example.com/dandelion1.jpg"
    ],
    "grass": [
        # Add actual grass image URLs here
        # Example: "https://example.com/grass1.jpg"
    ]
}

def download_image(url: str, save_path: Path):
    """Download an image from a URL"""
    try:
        print(f"Downloading {url}...")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        with open(save_path, 'wb') as f:
            f.write(response.content)
        
        print(f"  ✓ Saved to {save_path}")
        return True
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def main():
    """Download all sample images"""
    print("\n=== Downloading Sample Test Images ===\n")
    
    # Download dandelion images
    print("Downloading dandelion images...")
    for i, url in enumerate(SAMPLE_IMAGES["dandelion"], 1):
        save_path = DANDELION_DIR / f"dandelion_{i}.jpg"
        download_image(url, save_path)
    
    # Download grass images
    print("\nDownloading grass images...")
    for i, url in enumerate(SAMPLE_IMAGES["grass"], 1):
        save_path = GRASS_DIR / f"grass_{i}.jpg"
        download_image(url, save_path)
    
    print("\n=== Download Complete ===")
    print(f"Dandelion images: {len(list(DANDELION_DIR.glob('*.jpg')))}")
    print(f"Grass images: {len(list(GRASS_DIR.glob('*.jpg')))}")
    print("\nNote: To get more images, run the data pipeline:")
    print("  python run_data_pipeline.py")

if __name__ == "__main__":
    main()
