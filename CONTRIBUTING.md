# Contributing to Plant Classification MLOps Project

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## 🤝 How to Contribute

### Reporting Bugs

Before creating bug reports, please check existing issues. When creating a bug report, include:

- **Clear description** of the issue
- **Steps to reproduce** the behavior
- **Expected behavior** vs actual behavior
- **Screenshots** if applicable
- **Environment details** (OS, Python version, Docker version)
- **Error messages** and stack traces

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Clear description** of the feature
- **Use case** and motivation
- **Possible implementation** approach
- **Alternative solutions** you've considered

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Make your changes** following the code style guidelines
3. **Add tests** if applicable
4. **Update documentation** if needed
5. **Ensure all tests pass**
6. **Submit a pull request**

## 📝 Development Process

### Setting Up Development Environment

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/plant-classification-mlops.git
cd plant-classification-mlops

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-cov black flake8 mypy pre-commit

# Install pre-commit hooks
pre-commit install
```

### Branching Strategy

- `main`: Production-ready code
- `develop`: Development branch
- `feature/*`: New features
- `bugfix/*`: Bug fixes
- `hotfix/*`: Urgent fixes

### Commit Message Guidelines

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>(<scope>): <subject>

<body>

<footer>
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Adding/updating tests
- `chore`: Maintenance tasks

Examples:
```
feat(api): add batch prediction endpoint

Add new endpoint for processing multiple images in a single request.
Includes error handling and validation.

Closes #123
```

```
fix(model): resolve CUDA initialization error

Update Docker image to use CPU-only PyTorch to avoid CUDA errors
in environments without GPU support.
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src --cov-report=html tests/

# Run specific test file
pytest tests/test_api.py

# Run specific test
pytest tests/test_api.py::test_health_endpoint
```

### Writing Tests

- Place tests in the `tests/` directory
- Follow naming convention: `test_*.py`
- Use descriptive test names
- Include docstrings explaining test purpose
- Mock external dependencies

Example:
```python
def test_predict_endpoint_success():
    """Test successful prediction on valid image."""
    with open("tests/fixtures/dandelion.jpg", "rb") as f:
        response = client.post(
            "/predict",
            files={"file": ("test.jpg", f, "image/jpeg")}
        )
    
    assert response.status_code == 200
    assert "prediction" in response.json()
    assert "confidence" in response.json()
```

## 🎨 Code Style

### Python Code Style

We follow [PEP 8](https://pep8.org/) with some modifications:

- **Line length**: 88 characters (Black default)
- **Quotes**: Double quotes for strings
- **Imports**: Organized with `isort`
- **Type hints**: Use type annotations where applicable

### Formatting Tools

```bash
# Format code with Black
black src/ tests/

# Sort imports
isort src/ tests/

# Check style with flake8
flake8 src/ tests/

# Type checking with mypy
mypy src/
```

### Pre-commit Hooks

We use pre-commit hooks to ensure code quality:

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.3.0
    hooks:
      - id: black
  
  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
  
  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
```

## 📚 Documentation

### Code Documentation

- Use **docstrings** for all public functions, classes, and modules
- Follow [Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings) or [NumPy style](https://numpydoc.readthedocs.io/en/latest/format.html)
- Include **type hints** in function signatures

Example:
```python
def preprocess_image(image_path: str, target_size: Tuple[int, int] = (224, 224)) -> np.ndarray:
    """
    Preprocess an image for model inference.
    
    Args:
        image_path: Path to the input image file.
        target_size: Target dimensions (height, width) for resizing.
    
    Returns:
        Preprocessed image as numpy array with shape (height, width, channels).
    
    Raises:
        FileNotFoundError: If image file doesn't exist.
        ValueError: If image format is not supported.
    
    Example:
        >>> img = preprocess_image("path/to/image.jpg", target_size=(224, 224))
        >>> img.shape
        (224, 224, 3)
    """
    # Implementation here
```

### README Updates

When adding new features, update relevant sections in README.md:
- Installation instructions
- Usage examples
- API documentation
- Configuration options

## 🚀 Release Process

1. **Update version** in `setup.py`
2. **Update CHANGELOG.md** with changes
3. **Create release branch**: `release/vX.Y.Z`
4. **Run full test suite**
5. **Create pull request** to `main`
6. **Tag release** after merge: `git tag -a vX.Y.Z -m "Release vX.Y.Z"`
7. **Push tag**: `git push origin vX.Y.Z`

## 📋 Checklist for Pull Requests

Before submitting a pull request, ensure:

- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] Commit messages follow guidelines
- [ ] No merge conflicts with `main`
- [ ] Pre-commit hooks pass
- [ ] Changes are atomic and focused

## 🏷️ Issue Labels

We use labels to categorize issues:

- `bug`: Something isn't working
- `enhancement`: New feature or request
- `documentation`: Documentation improvements
- `good first issue`: Good for newcomers
- `help wanted`: Extra attention needed
- `question`: Further information requested
- `wontfix`: This will not be worked on

## 💬 Communication

- **GitHub Issues**: For bug reports and feature requests
- **Pull Request Comments**: For code review discussions
- **Discussions**: For general questions and ideas

## 🙏 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Project documentation

## 📝 Code of Conduct

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, gender identity and expression, level of experience, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

**Positive behavior includes:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards others

**Unacceptable behavior includes:**
- Trolling, insulting/derogatory comments, and personal attacks
- Public or private harassment
- Publishing others' private information without permission
- Other conduct which could reasonably be considered inappropriate

## ❓ Questions?

If you have questions about contributing, feel free to:
- Open an issue with the `question` label
- Start a discussion in GitHub Discussions

Thank you for contributing! 🎉
