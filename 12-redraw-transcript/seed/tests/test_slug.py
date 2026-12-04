import unittest
from slug import slugify

CASES = {
    "plain": ("Hello World", "hello-world"),
    "one_word": ("Python", "python"),
    "upper": ("LOUD TITLE", "loud-title"),
    "trim": ("  padded  ", "padded"),
    "double_space": ("a  b", "a-b"),
    "digits": ("Top 10 Tips", "top-10-tips"),
    "punct": ("Hi, there!", "hi-there"),
    "question": ("Why? Because.", "why-because"),
    "quotes": ("It's fine", "its-fine"),
    "colon": ("Part 1: Start", "part-1-start"),
    "mixed": ("MiXeD cAsE", "mixed-case"),
    "long": ("one two three four five", "one-two-three-four-five"),
    "single_char": ("x", "x"),
    "numbers": ("2026 plan", "2026-plan"),
    "ampersand": ("Tom & Jerry", "tom-jerry"),
    "parens": ("Done (almost)", "done-almost"),
    "slash": ("a/b", "ab"),
    "dash_kept": ("well-known fact", "well-known-fact"),
    "double_dash": ("a - b", "a-b"),
    "underscore": ("snake_case name", "snake-case-name"),
    "tab": ("a\tb", "a-b"),
    "end_dash": ("end -", "end"),
    "start_dash": ("- start", "start"),
    "empty": ("", ""),
    "spaces_only": ("   ", ""),
    "same": ("same", "same"),
    "two": ("two words", "two-words"),
    "caps_digits": ("V2 Release", "v2-release"),
    "dots": ("v1.2.3", "v123"),
    "comma_list": ("a, b, c", "a-b-c"),
    "hash": ("#tag", "tag"),
    "at": ("me@home", "mehome"),
    "plus": ("1+1", "11"),
    "star": ("*bold*", "bold"),
    "tilde": ("~home", "home"),
    "semi": ("a;b", "ab"),
}


def make(inp, want):
    def test(self):
        self.assertEqual(slugify(inp), want)
    return test


class SlugTests(unittest.TestCase):
    pass


for name, (inp, want) in CASES.items():
    setattr(SlugTests, "test_" + name, make(inp, want))

if __name__ == "__main__":
    unittest.main()
