"""Subprocess entry point for sandboxed Python execution."""

import sys
import json


def main():
    """Execute code passed as first argument."""
    if len(sys.argv) < 2:
        print(json.dumps({"error": "No code provided"}))
        sys.exit(1)

    code = sys.argv[1]

    try:
        exec(code)
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

