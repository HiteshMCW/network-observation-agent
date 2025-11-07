#!/usr/bin/env python3
"""
Test runner script for Network Orchestration Agent
Provides comprehensive test execution with different test suites
"""

import sys
import os
import argparse
import subprocess
from pathlib import Path
import time

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))


class TestRunner:
    """Comprehensive test runner for the agent"""
    
    def __init__(self):
        self.project_root = project_root
        self.test_dir = self.project_root / "tests"
        
    def run_command(self, command: list, description: str) -> bool:
        """Run a command and return success status"""
        print(f"\n{'='*60}")
        print(f"🧪 {description}")
        print(f"{'='*60}")
        print(f"Command: {' '.join(command)}")
        print("-" * 60)
        
        start_time = time.time()
        result = subprocess.run(command, cwd=self.project_root, capture_output=True, text=True)
        end_time = time.time()
        
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        
        duration = end_time - start_time
        status = "✅ PASSED" if result.returncode == 0 else "❌ FAILED"
        print(f"\n{status} (Duration: {duration:.2f}s)")
        
        return result.returncode == 0
    
    def run_unit_tests(self) -> bool:
        """Run unit tests"""
        command = [
            sys.executable, "-m", "pytest",
            "tests/unit/",
            "-v",
            "--tb=short",
            "-m", "not slow"
        ]
        return self.run_command(command, "Running Unit Tests")
    
    def run_integration_tests(self) -> bool:
        """Run integration tests"""
        command = [
            sys.executable, "-m", "pytest",
            "tests/integration/",
            "-v",
            "--tb=short"
        ]
        return self.run_command(command, "Running Integration Tests")
    
    def run_e2e_tests(self) -> bool:
        """Run end-to-end tests"""
        command = [
            sys.executable, "-m", "pytest",
            "tests/e2e/",
            "-v",
            "--tb=short"
        ]
        return self.run_command(command, "Running End-to-End Tests")
    
    def run_performance_tests(self) -> bool:
        """Run performance tests"""
        command = [
            sys.executable, "-m", "pytest",
            "tests/performance/",
            "-v",
            "--tb=short",
            "-m", "performance"
        ]
        return self.run_command(command, "Running Performance Tests")
    
    def run_quick_tests(self) -> bool:
        """Run quick tests (unit tests only)"""
        command = [
            sys.executable, "-m", "pytest",
            "tests/unit/",
            "-v",
            "--tb=short",
            "-m", "not slow"
        ]
        return self.run_command(command, "Running Quick Tests")
    
    def run_all_tests(self) -> bool:
        """Run all tests"""
        commands = [
            (["python", "-m", "pytest", "tests/unit/", "-v", "-m", "not slow"], "Unit Tests"),
            (["python", "-m", "pytest", "tests/integration/", "-v"], "Integration Tests"),
            (["python", "-m", "pytest", "tests/e2e/", "-v"], "End-to-End Tests"),
        ]
        
        all_passed = True
        
        for command, description in commands:
            if not self.run_command(command, f"Running {description}"):
                all_passed = False
                print(f"⚠️  {description} failed, continuing with other test suites...")
        
        return all_passed
    
    def run_coverage_tests(self) -> bool:
        """Run tests with coverage reporting"""
        command = [
            sys.executable, "-m", "pytest",
            "--cov=client",
            "--cov=server", 
            "--cov=config",
            "--cov-report=html",
            "--cov-report=term-missing",
            "--cov-report=xml",
            "-v",
            "tests/"
        ]
        return self.run_command(command, "Running Tests with Coverage")
    
    def run_specific_test(self, test_path: str) -> bool:
        """Run a specific test file or test"""
        command = [
            sys.executable, "-m", "pytest",
            test_path,
            "-v",
            "--tb=long"
        ]
        return self.run_command(command, f"Running Specific Test: {test_path}")
    
    def check_dependencies(self) -> bool:
        """Check if required dependencies are installed"""
        print("🔍 Checking test dependencies...")
        
        required_packages = [
            "pytest",
            "pytest-asyncio", 
            "pytest-cov",
            "pytest-mock",
            "psutil"
        ]
        
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
                print(f"✅ {package} is installed")
            except ImportError:
                missing_packages.append(package)
                print(f"❌ {package} is missing")
        
        if missing_packages:
            print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
            print("Install with: pip install " + " ".join(missing_packages))
            return False
        
        print("✅ All dependencies are installed")
        return True
    
    def generate_test_report(self) -> bool:
        """Generate comprehensive test report"""
        print("\n📊 Generating Test Report...")
        
        # This would typically integrate with CI/CD systems
        # For now, we'll create a simple summary
        
        report_content = f"""
# Network Orchestration Agent - Test Report

Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}

## Test Suites

- Unit Tests: Test individual components in isolation
- Integration Tests: Test interactions between components  
- End-to-End Tests: Test complete user workflows
- Performance Tests: Test performance and scalability

## Running Tests

### Quick Tests (Recommended for development)
```bash
python tests/run_tests.py --quick
```

### All Tests
```bash
python tests/run_tests.py --all
```

### Specific Test Suite
```bash
python tests/run_tests.py --unit
python tests/run_tests.py --integration
python tests/run_tests.py --e2e
python tests/run_tests.py --performance
```

### Coverage Report
```bash
python tests/run_tests.py --coverage
```

### Specific Test
```bash
python tests/run_tests.py --specific tests/unit/test_config.py
```

## Test Categories

- `@pytest.mark.unit`: Unit tests
- `@pytest.mark.integration`: Integration tests
- `@pytest.mark.e2e`: End-to-end tests  
- `@pytest.mark.performance`: Performance tests
- `@pytest.mark.slow`: Slow-running tests
- `@pytest.mark.mock`: Tests using mocks
- `@pytest.mark.real_api`: Tests using real APIs

## Best Practices

1. Run unit tests frequently during development
2. Run integration tests before committing
3. Run full test suite before releases
4. Use coverage reports to identify untested code
5. Mock external dependencies for reliable testing
        """
        
        report_file = self.project_root / "tests" / "TEST_REPORT.md"
        with open(report_file, 'w') as f:
            f.write(report_content)
        
        print(f"✅ Test report generated: {report_file}")
        return True


def main():
    """Main test runner"""
    parser = argparse.ArgumentParser(description="Network Orchestration Agent Test Runner")
    
    parser.add_argument(
        "--unit", action="store_true",
        help="Run unit tests only"
    )
    parser.add_argument(
        "--integration", action="store_true", 
        help="Run integration tests only"
    )
    parser.add_argument(
        "--e2e", action="store_true",
        help="Run end-to-end tests only"
    )
    parser.add_argument(
        "--performance", action="store_true",
        help="Run performance tests only"
    )
    parser.add_argument(
        "--quick", action="store_true",
        help="Run quick tests (unit tests only, excluding slow tests)"
    )
    parser.add_argument(
        "--all", action="store_true",
        help="Run all test suites"
    )
    parser.add_argument(
        "--coverage", action="store_true",
        help="Run tests with coverage reporting"
    )
    parser.add_argument(
        "--specific", type=str,
        help="Run specific test file or test"
    )
    parser.add_argument(
        "--check-deps", action="store_true",
        help="Check dependencies only"
    )
    parser.add_argument(
        "--report", action="store_true",
        help="Generate test report"
    )
    
    args = parser.parse_args()
    
    runner = TestRunner()
    
    # Print header
    print("🚀 Network Orchestration Agent Test Runner")
    print("=" * 60)
    
    # Check dependencies first
    if not runner.check_dependencies():
        print("\n❌ Dependency check failed. Please install missing packages.")
        sys.exit(1)
    
    if args.check_deps:
        print("\n✅ Dependencies check complete.")
        return
    
    if args.report:
        runner.generate_test_report()
        return
    
    # Run tests based on arguments
    success = True
    
    if args.unit:
        success = runner.run_unit_tests() and success
    elif args.integration:
        success = runner.run_integration_tests() and success
    elif args.e2e:
        success = runner.run_e2e_tests() and success
    elif args.performance:
        success = runner.run_performance_tests() and success
    elif args.quick:
        success = runner.run_quick_tests() and success
    elif args.all:
        success = runner.run_all_tests() and success
    elif args.coverage:
        success = runner.run_coverage_tests() and success
    elif args.specific:
        success = runner.run_specific_test(args.specific) and success
    else:
        # Default: run quick tests
        success = runner.run_quick_tests()
    
    # Print final result
    print("\n" + "=" * 60)
    if success:
        print("🎉 All tests completed successfully!")
        sys.exit(0)
    else:
        print("❌ Some tests failed. Please check the output above.")
        sys.exit(1)


if __name__ == "__main__":
    main()