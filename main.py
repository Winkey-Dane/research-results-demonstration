import asyncio
import sys

from qasync import QEventLoop

from core.app import Application


def main():
    app = Application(sys.argv)
    loop = QEventLoop(app.qtapp)
    asyncio.set_event_loop(loop)
    app.run()
    with loop:
        loop.run_forever()


if __name__ == "__main__":
    main()

#func