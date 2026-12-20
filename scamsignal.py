"""ScamSignal points out warning signs in a text message.

It runs on your computer, never opens a link, and keeps nothing.
Finding no warning signs does not mean a message is safe.
"""

import sys


def main() -> None:
    """Read a message from a file or the keyboard, then print its report."""
    if len(sys.argv) > 1:
        try:
            with open(sys.argv[1], encoding="utf-8", errors="replace") as file:
                text = file.read()
        except OSError as error:
            sys.exit(f"ScamSignal can't read that file: {error}")
    else:
        print("Paste the message, then press Enter and Ctrl+D:")
        text = sys.stdin.read()
    print(f"Got {len(text)} characters. No checks yet.")


if __name__ == "__main__":
    main()
