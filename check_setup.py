import sys

ok = sys.version_info >= (3, 11)
print(("OK  " if ok else "FAIL") + f"  Python {sys.version.split()[0]}")
for name in ["duckdb", "polars", "pandas", "pyarrow", "pandera", "streamlit", "pytest"]:
    try:
        m = __import__(name)
        print(f"OK    {name} {getattr(m, '__version__', '')}")
    except ImportError as e:
        print(f"FAIL  {name}: {e}")
        ok = False
print("\nAll good - setup complete." if ok else "\nSetup has problems.")