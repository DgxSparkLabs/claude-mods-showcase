import sys


def main(argv):
    name = argv[1]
    count = int(argv[2])
    for _ in range(count):
        print("hello " + name)


if __name__ == "__main__":
    main(sys.argv)
