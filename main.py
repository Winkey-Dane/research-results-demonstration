import sys
from core.app import Application


def main():
    app = Application(sys.argv)
    app.run()


if __name__ == "__main__":
    main()

#func