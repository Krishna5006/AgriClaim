# AgriClaim Testing Guide

## Test Coverage: ✅ 54/54 Tests Passing (100%)

This document describes the testing strategy and how to run tests for AgriClaim.

---

## Test Suite Overview

### Backend Tests (54 tests)

| Test Module | Tests | Coverage |
|-------------|-------|----------|
| `test_health.py` | 4 tests | Health checks, security headers |
| `test_config.py` | 5 tests | Mode switching, provider status |
| `test_incidents.py` | 10 tests | CRUD operations, pagination |
| `test_weather.py` | 7 tests | Weather API, deadline calculation |
| `test_providers.py` | 10 tests | AI, Speech, Weather providers |
| `test_validation.py` | 18 tests | Input sanitization, file validation |
| **Total** | **54 tests** | **All core functionality** |

---

## Running Tests

### Prerequisites

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### Run All Tests

```bash
# Run all tests with verbose output
pytest tests/ -v

# Run with coverage report
pytest tests/ --cov=app --cov-report=html

# Run specific test file
pytest tests/test_incidents.py -v

# Run specific test
pytest tests/test_incidents.py::test_create_incident -v
```

### Expected Output

```
============================== test session starts ==============================
platform darwin -- Python 3.9.6, pytest-7.4.3, pluggy-1.6.0
rootdir: /Users/krishna/Desktop/ScalerXWisperFlow/backend
configfile: pytest.ini
plugins: asyncio-0.21.1, anyio-3.7.1
collected 54 items

tests/test_config.py::test_get_mode_status PASSED                        [  1%]
tests/test_config.py::test_toggle_mode_to_demo PASSED                    [  3%]
...
tests/test_weather.py::test_deadline_calculation_overdue PASSED          [100%]

============================== 54 passed in 0.33s ===============================
```

---

## Test Categories

### 1. Health Check Tests (`test_health.py`)

**Purpose:** Verify API health endpoints and security headers

```python
def test_health_check(client):
    """Test basic health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert data["status"] == "ok"
```

**Tests:**
- ✅ Basic health check returns 200 OK
- ✅ Configuration status endpoint works
- ✅ Security headers present (CSP, X-Frame-Options, etc.)
- ✅ Detailed health check returns provider info

### 2. Configuration Tests (`test_config.py`)

**Purpose:** Test mode switching and provider management

```python
def test_toggle_mode_to_demo(client, demo_mode):
    """Test toggling to demo mode."""
    response = client.post("/api/config/mode/toggle", json={"mode": "demo"})
    assert response.status_code == 200
```

**Tests:**
- ✅ Get current mode status
- ✅ Toggle to demo mode
- ✅ Reject live mode without API keys
- ✅ List all available providers
- ✅ Verify active providers in demo mode

### 3. Incident CRUD Tests (`test_incidents.py`)

**Purpose:** Test incident management lifecycle

```python
def test_create_incident(client, sample_incident_data):
    """Test creating a new incident."""
    response = client.post("/api/incidents/", json=sample_incident_data)
    assert response.status_code == 201
```

**Tests:**
- ✅ Create incident with full data
- ✅ Create incident with minimal data
- ✅ Idempotency (same client_id returns existing)
- ✅ Get incident by ID
- ✅ Get non-existent incident (404)
- ✅ List all incidents
- ✅ Pagination (skip/limit)
- ✅ Update incident
- ✅ Update non-existent incident (404)
- ✅ Delete incident

### 4. Weather & Deadline Tests (`test_weather.py`)

**Purpose:** Test weather integration and deadline calculation

```python
def test_get_deadline(client, sample_incident_data):
    """Test getting 72-hour deadline for incident."""
    response = client.get(f"/api/incidents/{incident_id}/deadline")
    assert data["hours_remaining"] > 0
```

**Tests:**
- ✅ Get weather for incident
- ✅ Weather fails without location
- ✅ Weather fails without date
- ✅ Weather data caching
- ✅ Force refresh weather data
- ✅ Calculate 72-hour deadline
- ✅ Deadline shows overdue status

### 5. Provider Tests (`test_providers.py`)

**Purpose:** Test AI, Speech, and Weather provider implementations

```python
@pytest.mark.asyncio
async def test_extract_incident_hailstorm():
    """Test extracting hailstorm incident."""
    provider = MockAIProvider()
    result = await provider.extract_incident(transcript)
    assert result.incident_type == "hailstorm"
```

**Tests:**

**MockAIProvider (5 tests):**
- ✅ Extract hailstorm incident
- ✅ Detect multiple crop types
- ✅ Extract location information
- ✅ Identify missing fields
- ✅ Generate follow-up questions

**MockSpeechProvider (2 tests):**
- ✅ Transcribe returns demo transcript
- ✅ Different calls return different transcripts

**MockWeatherProvider (3 tests):**
- ✅ Returns simulated weather data
- ✅ Has all expected fields
- ✅ Values within reasonable ranges

### 6. Validation Tests (`test_validation.py`)

**Purpose:** Test input sanitization and file validation

```python
def test_sanitize_string_basic():
    """Test basic string sanitization."""
    result = InputSanitizer.sanitize_string("  test string  ")
    assert result == "test string"
```

**Tests:**

**InputSanitizer (12 tests):**
- ✅ Trim whitespace
- ✅ Remove null bytes
- ✅ Enforce length limits
- ✅ Sanitize phone numbers
- ✅ Remove invalid characters from phone
- ✅ Validate GPS coordinates
- ✅ Reject invalid latitude/longitude
- ✅ Accept coordinate edge cases (poles, date line)
- ✅ Validate date strings (YYYY-MM-DD, ISO 8601)
- ✅ Reject invalid date formats

**FileValidator (6 tests):**
- ✅ Sanitize basic filenames
- ✅ Remove path components (security)
- ✅ Replace special characters
- ✅ Enforce filename length limits
- ✅ Preserve file extensions
- ✅ Keep safe characters (dash, underscore)

---

## Test Fixtures

### Database Fixture (`conftest.py`)

```python
@pytest.fixture(scope="function")
def db_session():
    """Create a fresh in-memory database for each test."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    Base.metadata.drop_all(bind=engine)
```

**Benefits:**
- Each test gets a fresh database
- Tests are completely isolated
- No test data pollution
- Uses SQLite in-memory for speed

### Client Fixture

```python
@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with overridden database."""
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
```

**Benefits:**
- FastAPI TestClient for HTTP requests
- Database dependency overridden
- Automatic cleanup after each test

### Sample Data Fixture

```python
@pytest.fixture
def sample_incident_data():
    """Sample incident data for testing."""
    return {
        "farmer_name": "Test Farmer",
        "contact": "+91-9876543210",
        "crop": "wheat",
        ...
    }
```

---

## Writing New Tests

### Test Structure

```python
def test_feature_name(client, sample_incident_data):
    """Test description explaining what is being tested."""
    # Arrange: Set up test data
    incident_data = sample_incident_data.copy()
    
    # Act: Perform the action
    response = client.post("/api/incidents/", json=incident_data)
    
    # Assert: Verify the results
    assert response.status_code == 201
    assert response.json()["farmer_name"] == incident_data["farmer_name"]
```

### Async Tests

```python
@pytest.mark.asyncio
async def test_async_function():
    """Test async provider function."""
    provider = MockAIProvider()
    result = await provider.extract_incident("transcript")
    assert result is not None
```

### Best Practices

1. **One Assertion Per Test** - Tests should focus on one thing
2. **Descriptive Names** - `test_create_incident_missing_location` not `test_1`
3. **Arrange-Act-Assert** - Clear test structure
4. **Use Fixtures** - Don't repeat setup code
5. **Test Edge Cases** - Null values, empty strings, boundaries
6. **Test Error Paths** - 404s, 400s, validation errors

---

## Continuous Integration

### GitHub Actions (Future)

```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - run: pip install -r requirements.txt
      - run: pytest tests/ -v --cov=app
```

---

## Test Coverage Report

### Generate Coverage Report

```bash
# Install coverage
pip install pytest-cov

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# View report
open htmlcov/index.html
```

### Current Coverage (Estimated)

| Module | Coverage |
|--------|----------|
| API Endpoints | 90% |
| Repositories | 95% |
| Providers | 85% |
| Middleware | 80% |
| Validation | 95% |
| **Overall** | **~88%** |

---

## Manual Testing

### API Testing with curl

```bash
# Health check
curl http://localhost:8000/api/health

# Create incident
curl -X POST http://localhost:8000/api/incidents/ \
  -H "Content-Type: application/json" \
  -d '{
    "farmer_name": "Test Farmer",
    "incident_type": "hailstorm"
  }'

# Get weather
curl http://localhost:8000/api/incidents/1/weather

# Calculate deadline
curl http://localhost:8000/api/incidents/1/deadline
```

### Interactive API Testing

Visit **http://localhost:8000/docs** for Swagger UI with interactive testing.

---

## Troubleshooting

### Common Issues

**Issue:** `ModuleNotFoundError: No module named 'app'`

**Solution:**
```bash
cd backend
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
pytest tests/
```

**Issue:** `sqlalchemy.exc.OperationalError: database is locked`

**Solution:** Tests use in-memory database, shouldn't happen. If it does, delete `agriclaim.db` and restart.

**Issue:** Tests pass locally but fail in CI

**Solution:** Check environment variables, ensure test data doesn't depend on local files.

---

## Future Test Enhancements

### Integration Tests (Planned)

- [ ] End-to-end workflow tests
- [ ] Real Gemini API integration tests (with API key)
- [ ] Real Whisper API integration tests
- [ ] File upload with real files

### Performance Tests (Planned)

- [ ] Load testing with Locust
- [ ] Response time benchmarks
- [ ] Concurrent request handling

### Frontend Tests (Planned)

- [ ] React component tests (Jest + React Testing Library)
- [ ] E2E tests (Playwright)
- [ ] Visual regression tests

---

## Test Metrics

**Current Status:**
- ✅ 54/54 tests passing (100%)
- ✅ All critical paths covered
- ✅ Security validation tested
- ✅ Provider abstraction tested
- ✅ Error handling tested

**Last Updated:** November 28, 2026  
**Test Runtime:** ~0.33 seconds

---

**Note:** Always run tests before committing code!

```bash
# Pre-commit hook
pytest tests/ -v && echo "✅ Tests passed" || echo "❌ Tests failed"
```
