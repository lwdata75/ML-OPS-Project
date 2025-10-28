#!/bin/bash
# Build Docker image locally

set -e

echo "=================================="
echo "Building Docker Image"
echo "=================================="

IMAGE_NAME="plant-classifier-api"
IMAGE_TAG="${1:-latest}"

echo "Image: $IMAGE_NAME:$IMAGE_TAG"

# Build the image
docker build -t $IMAGE_NAME:$IMAGE_TAG .

echo ""
echo "✅ Image built successfully!"
echo ""
echo "Image details:"
docker images | grep $IMAGE_NAME

echo ""
echo "To test the image:"
echo "  docker run -p 8000:8000 $IMAGE_NAME:$IMAGE_TAG"
