# Testing Guide for Network Orchestration Agent

## Quick Start

### 1. Install Test Dependencies
```bash
cd networkingAgent
pip install -r tests/requirements.txt
```

### 2. Run Quick Tests
```bash
python tests/run_tests.py --quick
```

### 3. Run All Tests
```bash
python tests/run_tests.py --all
```

## Test Categories

### 🧪 Unit Tests
Test individual components in isolation.

```bash
python tests/run_tests.py --unit
```

**What's tested:**
- Configuration management
- Meraki client functionality
- MCP client operations
- Error handling
- Data validation

### 🔗 Integration Tests
Test interactions between components.

```bash
python tests/run_tests.py --integration
```

**What's tested:**
- MCP server tool routing
- Client-server communication
- Component interactions
- API integration

### 🎯 End-to-End Tests
Test complete user workflows.

```bash
python tests/run_tests.py --e2e
```

**What's tested:**
- All execution modes
- Real user scenarios
- Policy-driven workflows
- Error recovery

### ⚡ Performance Tests
Test performance and scalability.

```bash
python tests/run_tests.py --performance
```

**What's tested:**
- Response times
- Concurrent execution
- Memory usage
- Load handling

## Test Commands

### Running Specific Tests

#### Single Test File
```bash
python tests/run_tests.py --specific tests/unit/test_config.py
```

#### Single Test Function
```bash
python -m pytest tests/unit/test_config.py::TestConfig::test_config_initialization -v
```

#### Tests by Marker
```bash
# Run only fast tests
python -m pytest -m "not slow" -v

# Run only performance tests
python -m pytest -m performance -v

# Run only mock tests
python -m pytest -m mock -v
```

### Coverage Reporting
```bash
python tests/run_tests.py --coverage
```

This generates:
- HTML coverage report (`htmlcov/index.html`)
- Terminal coverage summary
- XML coverage report for CI/CD

### Debug Mode
```bash
python -m pytest tests/unit/test_config.py -v -s --tb=long
```

## Writing Tests

### Basic Test Structure

```python
import pytest
from unittest.mock import AsyncMock, MagicMock

class TestMyComponent:
    def test_basic_functionality(self, fixture):
        # Arrange
        setup_data = create_test_data()
        
        # Act
        result = component_under_test(setup_data)
        
        # Assert
        assert result.success is True
        assert "expected" in result.message
```

### Async Tests

```python
@pytest.mark.asyncio
async def test_async_functionality(self, async_fixture):
    # Arrange
    mock_client = AsyncMock()
    mock_client.get_data = AsyncMock(return_value=test_data)
    
    # Act
    result = await async_function(mock_client)
    
    # Assert
    assert result is not None
```

### Using Fixtures

```python
def test_with_fixture(self, mock_config, mock_meraki_data):
    # Use provided fixtures
    assert mock_config.network_id == "L_TEST_123"
    assert len(mock_meraki_data["networks"]) > 0
```

### Mocking External Dependencies

```python
def test_with_mocks(self):
    with patch('module.external_api') as mock_api:
        mock_api.return_value = {"success": True}
        
        result = function_using_api()
        
        mock_api.assert_called_once()
        assert result["success"] is True
```

## Test Fixtures

### Available Fixtures

- `mock_config` - Mock configuration with test values
- `mock_meraki_data` - Comprehensive mock API data
- `mock_aiohttp_response` - Mock HTTP response
- `mock_meraki_client` - Mock Meraki client
- `temp_dir` - Temporary directory for test files
- `async_test_runner` - Helper for async test execution

### Creating Custom Fixtures

```python
@pytest.fixture
def custom_test_data():
    return {
        "test_key": "test_value",
        "test_list": [1, 2, 3]
    }

def test_with_custom_fixture(self, custom_test_data):
    assert custom_test_data["test_key"] == "test_value"
```

## Test Data Management

### Using Test Data Generators

```python
from tests.test_utilities import TestDataGenerator

def test_with_generated_data(self):
    # Generate test networks
    networks = TestDataGenerator.generate_networks("123456", 10)
    
    assert len(networks) == 10
    assert all(net["organizationId"] == "123456" for net in networks)
```

### Temporary Files

```python
def test_with_temp_file(self, temp_dir):
    # Create temporary file
    test_file = temp_dir / "test.txt"
    test_file.write_text("test content")
    
    # Use file in test
    result = process_file(test_file)
    
    # File is automatically cleaned up
```

## Performance Testing

### Running Performance Tests

```bash
python tests/run_tests.py --performance
```

### Performance Monitoring

```python
from tests.test_utilities import PerformanceMonitor

def test_performance():
    monitor = PerformanceMonitor()
    monitor.start()
    
    # Run code to test
    result = expensive_operation()
    
    monitor.checkpoint("operation_complete")
    
    report = monitor.get_report()
    assert report["total_time"] < 1.0  # Should complete in < 1 second
```

## Debugging Tests

### Running Tests with Debugger

```bash
python -m pytest tests/unit/test_config.py --pdb
```

### Verbose Output

```bash
python -m pytest tests/unit/test_config.py -v -s
```

### Showing Local Variables

```bash
python -m pytest tests/unit/test_config.py -v --tb=short
```

### Running Specific Test Methods

```bash
python -m pytest tests/unit/test_config.py::TestConfig::test_config_validation -v
```

## Test Best Practices

### 1. Test Naming
- Use descriptive names that explain what is being tested
- Follow the pattern: `test_[scenario]_[expected_behavior]`
- Examples:
  - `test_config_validation_missing_required_vars`
  - `test_meraki_client_success_response`
  - `test_uplink_management_overloaded_wan`

### 2. Test Structure
- Follow Arrange-Act-Assert pattern
- Keep tests small and focused
- One assertion per test when possible
- Test both success and failure scenarios

### 3. Mocking
- Mock external dependencies (APIs, databases)
- Use realistic mock data
- Verify mock calls and interactions
- Don't mock the system under test

### 4. Test Data
- Use test data generators for scalability
- Keep test data minimal but realistic
- Clean up test data after tests
- Use fixtures for common test data

### 5. Async Testing
- Use `@pytest.mark.asyncio` for async tests
- Mock async functions with `AsyncMock`
- Use `await` for async calls
- Test both success and error scenarios

## Common Issues and Solutions

### Issue: Tests Fail with Import Errors
**Solution:** Ensure project root is in Python path
```python
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
```

### Issue: Async Tests Don't Run
**Solution:** Install pytest-asyncio and use marker
```bash
pip install pytest-asyncio
@pytest.mark.asyncio
async def my_test():
    # test code
```

### Issue: Mock Not Working
**Solution:** Patch the correct import path
```python
# Patch where the object is used, not where it's defined
with patch('client.mcp_client.ChatGoogleGenerativeAI'):
    # test code
```

### Issue: Tests Are Slow
**Solution:** Use mocks and avoid real I/O
```python
# Use mocks instead of real API calls
mock_api = AsyncMock(return_value=test_data)
```

### Issue: Flaky Tests
**Solution:** Make tests independent and deterministic
- Don't rely on execution order
- Use fixed test data
- Avoid time-dependent assertions
- Use proper cleanup

## CI/CD Integration

### GitHub Actions
Tests automatically run on:
- Push to main/develop branches
- Pull requests
- Tagged releases

### Local Pre-commit Checks
```bash
# Run tests before committing
python tests/run_tests.py --quick

# Check code quality
flake8 . --count --select=E9,F63,F7,F82
black --check .
isort --check-only .
```

### Coverage Requirements
- Unit tests: 90%+ coverage
- Integration tests: 80%+ coverage
- Overall: 85%+ coverage

## Troubleshooting

### Test Discovery Issues
```bash
# Check pytest can find tests
python -m pytest --collect-only

# Check specific test file
python -m pytest --collect-only tests/unit/test_config.py
```

### Dependency Issues
```bash
# Install test dependencies
pip install -r tests/requirements.txt

# Check pytest version
python -m pytest --version
```

### Environment Issues
```bash
# Check Python path
python -c "import sys; print(sys.path)"

# Check current working directory
pwd
```

## Test Results Interpretation

### Success Indicators
- ✅ All tests pass
- 📊 Coverage meets requirements
- ⚡ Performance benchmarks met
- 🔒 Security tests pass

### Failure Analysis
1. **Check test output** for error messages
2. **Review stack trace** for failure location
3. **Examine test data** for issues
4. **Verify mocks** are configured correctly
5. **Check environment** setup

## Contributing to Tests

### Adding New Tests
1. Identify appropriate test category (unit/integration/e2e)
2. Create test file in correct directory
3. Use existing fixtures when possible
4. Follow naming conventions
5. Add appropriate markers
6. Update documentation if needed

### Test Review Checklist
- [ ] Test has descriptive name
- [ ] Test follows AAA pattern
- [ ] Test is independent
- [ ] Test has appropriate assertions
- [ ] Test handles edge cases
- [ ] Test uses appropriate mocks
- [ ] Test is documented

### Performance Test Guidelines
- Establish baseline measurements
- Use realistic test data
- Monitor resource usage
- Include multiple load levels
- Document performance expectations

## Resources

### Documentation
- [Pytest Documentation](https://docs.pytest.org/)
- [Mock Documentation](https://docs.python.org/3/library/unittest.mock.html)
- [AsyncIO Testing](https://pytest-asyncio.readthedocs.io/)

### Tools
- **Testing Framework**: pytest
- **Mocking**: unittest.mock, pytest-mock
- **Coverage**: pytest-cov
- **Performance**: pytest-benchmark
- **Async Testing**: pytest-asyncio

### Support
- Check existing tests for examples
- Review test strategy document
- Consult team members for guidance
- Use GitHub issues for test-related problems