import asyncio
import sys

from qasync import QEventLoop

from core.app import Application


def main():
    app = Application(sys.argv)
    print("app init")
    loop = QEventLoop(app.qtapp)
    asyncio.set_event_loop(loop)
    app.run()
    print("app start")
    with loop:
        loop.run_forever()


if __name__ == "__main__":
    main()

#func