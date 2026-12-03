"""最小单元索引实验的本地确定性命令行入口。"""

import sys

import runner


def main(argv=None) -> int:
    return runner.main(argv)


if __name__ == "__main__":
    sys.exit(main())
