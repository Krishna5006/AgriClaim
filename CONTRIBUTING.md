# Contributing to AgriClaim

Thank you for your interest in contributing to AgriClaim! This document provides guidelines for contributing to the project.

## 🚀 Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/agriclaim.git
   cd agriclaim
   ```
3. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 🛠️ Development Setup

### Prerequisites

- Docker and Docker Compose
- For local development (optional):
  - Node.js 18+ and npm
  - Python 3.11+
  - pip and virtualenv

### Running Locally

**With Docker (recommended):**
```bash
docker compose up --build
```

**Without Docker:**

Backend:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```

## 📝 Code Style

### Python (Backend)

- Follow **PEP 8** style guide
- Use **type hints** for all functions
- Maximum line length: 100 characters
- Use **docstrings** for all public functions and classes
- Format with `black` (if available)

Example:
```python
def process_incident(incident_id: int, user_input: str) -> IncidentResult:
    """
    Process incident data and extract relevant information.
    
    Args:
        incident_id: Unique identifier for the incident
        user_input: Raw user input text
        
    Returns:
        Processed incident result with extracted fields
    """
    # Implementation
    pass
```

### TypeScript/React (Frontend)

- Use **functional components** with hooks
- Follow **Airbnb style guide** where applicable
- Use **TypeScript interfaces** for all data structures
- Prefer **named exports** over default exports
- Component files should use PascalCase
- Use Tailwind CSS classes (avoid inline styles)

Example:
```typescript
interface IncidentFormProps {
  onSubmit: (data: IncidentData) => void;
  isLoading: boolean;
}

export function IncidentForm({ onSubmit, isLoading }: IncidentFormProps) {
  // Implementation
}
```

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest app/tests/ -v
```

**All new features must include tests:**
- Unit tests for business logic
- Integration tests for API endpoints
- Mock external dependencies

### Frontend Tests

```bash
cd frontend
npm test
```

**Test coverage expectations:**
- Component rendering tests
- User interaction tests
- API integration tests

## 📦 Submitting Changes

### Commit Messages

Use clear, descriptive commit messages:

```
feat: Add voice recording component
fix: Resolve GPS permission handling issue
docs: Update API documentation
refactor: Extract weather service logic
test: Add incident creation tests
```

**Format:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `refactor:` Code refactoring
- `test:` Adding tests
- `chore:` Maintenance tasks

### Pull Request Process

1. **Update documentation** if needed
2. **Add tests** for new features
3. **Ensure all tests pass**:
   ```bash
   pytest backend/app/tests/
   npm test --prefix frontend
   ```
4. **Build Docker containers successfully**:
   ```bash
   docker compose build
   ```
5. **Update PROJECT_STATUS.md** if completing a tracked task
6. **Create a Pull Request** with:
   - Clear title describing the change
   - Description of what was changed and why
   - Screenshots for UI changes
   - Reference to related issues

### Pull Request Checklist

- [ ] Code follows project style guidelines
- [ ] Tests added for new features
- [ ] All tests pass locally
- [ ] Docker build succeeds
- [ ] Documentation updated (README, API docs, etc.)
- [ ] No secrets or API keys committed
- [ ] Commit messages are clear
- [ ] PR description is complete

## 🐛 Reporting Bugs

**Before creating a bug report:**
1. Check [existing issues](https://github.com/Krishna5006/AgriClaim/issues)
2. Verify the bug in the latest version
3. Test in Demo Mode (without external APIs)

**Bug report should include:**
- **Description:** Clear summary of the bug
- **Steps to reproduce:** Numbered list
- **Expected behavior:** What should happen
- **Actual behavior:** What actually happens
- **Environment:**
  - OS and version
  - Browser (if frontend issue)
  - Docker version
  - Demo or Live AI mode
- **Screenshots/logs:** If applicable

## ✨ Suggesting Features

**Feature requests should include:**
- **Problem statement:** What problem does this solve?
- **Proposed solution:** How should it work?
- **Alternatives considered:** Other approaches you thought about
- **Impact:** Who benefits from this feature?
- **Implementation notes:** Technical details (if applicable)

## 🏗️ Project Structure Guidelines

### Adding New Backend Endpoints

1. Create route handler in `backend/app/api/`
2. Define Pydantic schemas in `backend/app/schemas/`
3. Add database models in `backend/app/models/` (if needed)
4. Implement business logic in `backend/app/services/`
5. Add tests in `backend/app/tests/`
6. Update API documentation

### Adding New Frontend Components

1. Create component in appropriate `frontend/src/features/` directory
2. Add TypeScript interfaces in `frontend/src/types/`
3. Create API client functions in `frontend/src/api/`
4. Add Zustand store slice if state management needed
5. Write component tests
6. Update documentation

### Adding New Provider Integrations

1. Create base abstract class in `backend/app/services/{type}/base.py`
2. Implement provider in `backend/app/services/{type}/provider_name.py`
3. Update `backend/app/config.py` factory function
4. Add mock provider for testing
5. Document configuration in README
6. Add tests for provider

## 🔒 Security Guidelines

**Never commit:**
- API keys or secrets
- `.env` files
- Database files
- Uploaded evidence files
- Personal information

**Always:**
- Validate all user inputs
- Sanitize filenames
- Use parameterized SQL queries (via SQLAlchemy)
- Check file types and sizes
- Handle errors gracefully (no stack traces to users)
- Use HTTPS in production recommendations
- Follow principle of least privilege

**Report security vulnerabilities privately** - do not create public issues for security bugs.

## 📋 Areas Where We Need Help

### High Priority

- [ ] Multi-language support (Tamil, Telugu, Marathi)
- [ ] Improved AI prompt engineering for better extraction
- [ ] Mobile app (React Native or Flutter)
- [ ] Accessibility improvements (WCAG 2.1 AA)
- [ ] Performance optimization

### Medium Priority

- [ ] Additional weather data sources
- [ ] Video evidence support
- [ ] Advanced PDF customization
- [ ] Integration with government APIs
- [ ] SMS/WhatsApp notifications

### Low Priority

- [ ] Dark mode theme
- [ ] Additional chart/visualization
- [ ] Export to other formats (Excel, Word)
- [ ] Batch processing for multiple incidents

## 💬 Communication

- **GitHub Issues:** Bug reports and feature requests
- **Pull Requests:** Code contributions and discussions
- **Documentation:** Keep README and PROJECT_STATUS.md updated

## 📚 Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Docker Documentation](https://docs.docker.com/)
- [PMFBY Guidelines](https://pmfby.gov.in/)

## ❓ Questions?

If you have questions about contributing:
1. Check existing documentation
2. Search closed issues
3. Create a new issue with the `question` label

## 🙏 Thank You!

Every contribution helps make AgriClaim better for Indian farmers. We appreciate your time and effort!

---

**Made with 🌾 by the community, for farmers**
