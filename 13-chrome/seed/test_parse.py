from parse import parse

def test_basic():
    assert parse("a=1;b=2") == {"a": "1", "b": "2"}

def test_empty():
    assert parse("") == {}

def test_spaces():
    assert parse(" a = 1 ") == {"a": "1"}

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("pass", name)
    print("3 passed")
