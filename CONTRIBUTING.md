# Contributing to NexusEye

Thank you for your interest in contributing to NexusEye. This document provides guidelines for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork locally
3. Create a feature branch from `main`
4. Make your changes
5. Test thoroughly
6. Submit a Pull Request

## Development Setup

```bash
# Clone
git clone https://github.com/<your-username>/NexusEye.git
cd NexusEye

# Start infrastructure
docker compose up postgres elasticsearch redis -d

# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## Code Style

- **Python**: Follow PEP 8. Use type hints. Async-first.
- **JavaScript/React**: Functional components with hooks. ES6+.
- **CSS**: Use CSS custom properties defined in `index.css`.
- **Commits**: Use clear, descriptive commit messages.

## Pull Request Guidelines

- Keep PRs focused on a single feature or fix
- Update documentation if adding new features
- Ensure the frontend builds without errors (`npm run build`)
- Add comments for non-obvious logic

## Reporting Issues

- Use GitHub Issues for bug reports and feature requests
- Include steps to reproduce for bugs
- Check existing issues before creating duplicates

## Code of Conduct

Be respectful, inclusive, and constructive. We're all here to build something great.

---

<sub>Maintained by [@mrceha](https://github.com/mrceha)</sub>
