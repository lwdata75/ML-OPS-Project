# Test Images for Plant Classification

This folder contains sample images for testing the ML classifier.

## Folder Structure

```
test_images/
├── dandelion/     # Sample dandelion images
└── grass/         # Sample grass images
```

## How to Add Test Images

### Option 1: Use Your Own Images

1. Add dandelion images to `test_images/dandelion/`
2. Add grass images to `test_images/grass/`

Supported formats: `.jpg`, `.jpeg`, `.png`

### Option 2: Download Sample Images from the Web

You can download free plant images from:
- **Unsplash**: https://unsplash.com/s/photos/dandelion
- **Pexels**: https://www.pexels.com/search/grass/
- **Pixabay**: https://pixabay.com/images/search/dandelion/

### Option 3: Run Data Pipeline to Get Images

If you haven't run the data pipeline yet:

```bash
# Activate virtual environment
.\venv\Scripts\activate

# Run data pipeline (downloads images from URLs)
python run_data_pipeline.py
```

Then copy some images:

```powershell
# Copy 5 dandelion images
Copy-Item "data/raw/dandelion/*" -Destination "test_images/dandelion/" -Force | Select-Object -First 5

# Copy 5 grass images
Copy-Item "data/raw/grass/*" -Destination "test_images/grass/" -Force | Select-Object -First 5
```

## Using Test Images

### With Streamlit Web App

1. Start Streamlit: `streamlit run streamlit_app.py`
2. Upload images from `test_images/dandelion/` or `test_images/grass/`
3. Click "Classify Image"
4. See prediction results

### With FastAPI

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_images/dandelion/image.jpg"
```

### With Python

```python
from fastai.vision.all import load_learner

# Load model
learner = load_learner("models/plant_classifier_final.pkl")

# Test prediction
prediction = learner.predict("test_images/dandelion/test.jpg")
print(f"Prediction: {prediction[0]}")
print(f"Confidence: {prediction[2].max():.2%}")
```

## Example Images Needed

For a complete demo, add:
- **5-10 dandelion images** (yellow flowers with stems)
- **5-10 grass images** (green grass, lawn, field)

Make sure images are:
- Clear and well-lit
- Focused on the subject
- Minimum 224x224 pixels (will be resized)

## Quick Test

After adding images, test with:

```bash
# Start API
python run_api.py

# Start Streamlit (in another terminal)
streamlit run streamlit_app.py
```

Then upload images from this folder!
