# Writing and running tests

## Test file

Add backend authentication tests to `Test/test_auth_routes.py`. The suite uses
Python's built-in `unittest` framework. Group related tests in a
`unittest.TestCase` class, and name each test method with the `test_` prefix.

Example:

```python
class ExampleTests(unittest.TestCase):
    def test_expected_behavior(self):
        self.assertEqual(2 + 2, 4)
```

The existing tests cover registration, login, authenticated-user checks, user
listing, and Docker/Neon dual-storage behavior. They mock database operations,
so they do not require a live database or Neon connection.

## Run tests

Run commands from the repository root (`D:\Fast_API`). Run the full test suite:

```cmd
.\.venv\Scripts\python.exe -m unittest discover -s Test -p "test_*.py" -v
```

Run only the auth test file:

```cmd
.\.venv\Scripts\python.exe -m unittest discover -s Test -p "test_auth_routes.py" -v
```

## Save test output

Save the latest full test run to `logs\auth_test_log.txt`:

```cmd
.\.venv\Scripts\python.exe -m unittest discover -s Test -p "test_*.py" -v > logs\auth_test_log.txt 2>&1
```

This overwrites the log on each run. To append instead, change `>` to `>>`.
