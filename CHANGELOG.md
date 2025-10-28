# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-10-28

### Added

#### Data Pipeline
- Automated data extraction from URLs
- Image preprocessing with resize and normalization
- Train/validation/test split generation (759 total images)
- Feature store implementation
- PostgreSQL database integration for metadata

#### Model Training
- FastAI ResNet34 architecture implementation
- Transfer learning from ImageNet weights
- MLflow experiment tracking integration
- Model versioning and metadata storage
- S3/MinIO model registry
- Training scripts with and without MLflow

#### API & Web Interface
- FastAPI REST API with health checks
- Single image prediction endpoint
- Batch prediction endpoint
- OpenAPI/Swagger documentation
- Streamlit web interface for image upload and classification
- Model handler with CPU optimization

#### DevOps & Deployment
- Docker multi-stage builds
- CPU-optimized PyTorch installation
- Kubernetes deployment manifests
  - Namespace configuration
  - ConfigMap for environment variables
  - Deployment with 2 replicas
  - Horizontal Pod Autoscaler (2-5 replicas)
  - LoadBalancer service with NodePort 30800
- GitHub Actions CI/CD pipeline
  - Automated Docker image build
  - GitHub Container Registry integration
  - Kubernetes rolling deployment
  - Health check verification
- Prometheus monitoring integration
- Docker Compose configurations for full stack

#### Documentation
- Comprehensive README with quick start guide
- API documentation with examples
- Kubernetes deployment guide
- CI/CD setup instructions
- Contributing guidelines
- MIT License
- Issue and PR templates
- Dependabot configuration
- GitHub setup guide

#### Scripts
- PowerShell build scripts for Docker
- Kubernetes deployment scripts
- Cleanup scripts
- Batch files for Windows users

### Project Statistics
- **Total Images**: 759 (processed)
- **Model Architecture**: ResNet34
- **Validation Accuracy**: 43.42%
- **Docker Image Size**: 3.7GB (CPU-optimized)
- **Kubernetes Replicas**: 2-5 (auto-scaling)
- **API Response Time**: <100ms average

## [Unreleased]

### Planned Features
- [ ] Support for additional plant species
- [ ] A/B testing framework for model versions
- [ ] Data drift monitoring
- [ ] Cloud platform integration (AWS/GCP/Azure)
- [ ] Model explainability (SHAP/LIME)
- [ ] Redis caching layer
- [ ] Authentication and rate limiting
- [ ] Mobile app integration
- [ ] Real-time model retraining pipeline
- [ ] Advanced monitoring with Grafana dashboards

---

## Version History

### Version Naming Convention

- **Major version** (X.0.0): Breaking changes, major architectural changes
- **Minor version** (0.X.0): New features, backward-compatible changes
- **Patch version** (0.0.X): Bug fixes, documentation updates

### Change Categories

- **Added**: New features
- **Changed**: Changes in existing functionality
- **Deprecated**: Soon-to-be removed features
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security vulnerability fixes

---

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

When contributing, please update this CHANGELOG with your changes under the `[Unreleased]` section.
