# Toby's Scripts

Automation scripts and tools created by Toby.

## DFR Testing

- `dfr_test.py` - Basic site health check
- `dfr_deep_test.py` - Comprehensive user flow testing

## Usage

```bash
# Requires playwright
pip install playwright
playwright install chromium

# Run tests
python dfr_test.py
python dfr_deep_test.py
```

## Adding to VPS

```bash
scp script.py root@137.220.62.253:/root/
```
