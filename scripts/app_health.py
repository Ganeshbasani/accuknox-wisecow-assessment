#!/usr/bin/env python3

import sys
import urllib.error
import urllib.request


def check_application(url):
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            status = response.status

            if 200 <= status < 400:
                print(f"UP: {url} returned HTTP {status}")
                return 0

            print(f"DOWN: {url} returned HTTP {status}")
            return 1

    except urllib.error.HTTPError as error:
        print(f"DOWN: {url} returned HTTP {error.code}")
        return 1

    except (urllib.error.URLError, TimeoutError, OSError) as error:
        print(f"DOWN: {url} could not be reached: {error}")
        return 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 app_health.py <URL>")
        sys.exit(2)

    sys.exit(check_application(sys.argv[1]))
