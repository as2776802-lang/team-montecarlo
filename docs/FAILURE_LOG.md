# Failure Log

## Issue 1: ModuleNotFoundError After Project Restructuring

### Problem
The serial program failed with:

ModuleNotFoundError: No module named 'mc'

### Cause
The shared module mc.py was moved to src/distributed/, but serial_pi.py was searching in the wrong directory.

### Solution
Updated the Python import path in src/serial/serial_pi.py:

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "distributed"))

### Verification
Rebuilt Docker and successfully executed the serial program.

Ran:

docker compose exec mpi python3 tests/test_correctness.py

### Result
Dimension 2: PASS
Dimension 3: PASS

Overall: PASS

### Status
Resolved.