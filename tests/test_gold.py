from collections.abc import Callable

from bench.dataset import Instance, gold_from_patch, levels, normalize_path, official_gold, parse_patch

SOURCE = b'''import os


def helper(x):
    def inner():
        return x
    return inner()


class Shape:
    sides = 0

    def __init__(self, n):
        self.n = n

    @property
    def area(self):
        return self.n * 2

    def grow(self):
        self.n += 1
'''

PATCH = """diff --git a/pkg/shape.py b/pkg/shape.py
index 111..222 100644
--- a/pkg/shape.py
+++ b/pkg/shape.py
@@ -5,3 +5,3 @@ def helper(x):
     def inner():
-        return x
+        return x + 1
     return inner()
@@ -16,3 +16,3 @@ class Shape:
     @property
     def area(self):
-        return self.n * 2
+        return self.n * 3
@@ -19,0 +20,3 @@ class Shape:
+    def shrink(self):
+        self.n -= 1
+
diff --git a/pkg/tests/test_shape.py b/pkg/tests/test_shape.py
--- a/pkg/tests/test_shape.py
+++ b/pkg/tests/test_shape.py
@@ -1 +1 @@
-old
+new
diff --git a/docs/changes.rst b/docs/changes.rst
--- a/docs/changes.rst
+++ b/docs/changes.rst
@@ -1 +1,2 @@
 title
+entry
"""


def read(sources: dict[str, bytes]) -> Callable[[str], bytes | None]:
    return lambda path: sources.get(path)


def test_parse_patch_tracks_old_lines_and_pure_insertions() -> None:
    files = parse_patch(PATCH)
    assert [f.path for f in files] == ["pkg/shape.py", "pkg/tests/test_shape.py", "docs/changes.rst"]
    shape = files[0]
    assert shape.removed == {6, 18}
    assert shape.insertions == [(19, 20)]
    assert files[2].insertions == [(1, 2)]


def test_removed_line_starting_with_dashes_stays_in_hunk() -> None:
    patch = "--- a/m.py\n+++ b/m.py\n@@ -1,2 +1,1 @@\n--- not a header\n keep\n"
    files = parse_patch(patch)
    assert len(files) == 1
    assert files[0].removed == {1}
    assert files[0].old_path == "m.py"


def test_new_and_deleted_files() -> None:
    patch = ("diff --git a/new.py b/new.py\nnew file mode 100644\n--- /dev/null\n+++ b/new.py\n@@ -0,0 +1,2 @@\n+a\n+b\n"
             "diff --git a/gone.py b/gone.py\ndeleted file mode 100644\n--- a/gone.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-x\n")
    new, gone = parse_patch(patch)
    assert (new.old_path, new.new_path, new.insertions) == (None, "new.py", [(0, 1)])
    assert (gone.old_path, gone.new_path, gone.removed) == ("gone.py", None, {1})


def test_gold_from_patch_maps_hunks_to_entities() -> None:
    files, entities = gold_from_patch(PATCH, read({"pkg/shape.py": SOURCE}))
    assert files == ["pkg/shape.py"]
    assert entities == ["pkg/shape.py:helper", "pkg/shape.py:Shape.area", "pkg/shape.py:Shape"]


def test_insertion_at_start_of_body_belongs_to_function() -> None:
    patch = "--- a/pkg/shape.py\n+++ b/pkg/shape.py\n@@ -13,1 +13,2 @@\n     def __init__(self, n):\n+        assert n\n"
    assert gold_from_patch(patch, read({"pkg/shape.py": SOURCE}))[1] == ["pkg/shape.py:Shape.__init__"]


def test_module_level_change_is_file_only() -> None:
    patch = "--- a/pkg/shape.py\n+++ b/pkg/shape.py\n@@ -1,1 +1,1 @@\n-import os\n+import sys\n"
    assert gold_from_patch(patch, read({"pkg/shape.py": SOURCE})) == (["pkg/shape.py"], [])


def test_levels_follow_locagent_granularity() -> None:
    gold = levels(["a/b.py:Shape.__init__", "a/b.py:Shape.grow", "a/b.py:helper", "c.py:Other"])
    assert gold.files == ["a/b.py", "c.py"]
    assert gold.modules == ["a/b.py:Shape", "a/b.py:helper", "c.py:Other"]
    assert gold.functions == ["a/b.py:Shape", "a/b.py:Shape.grow", "a/b.py:helper", "c.py:Other"]


def test_official_gold_uses_edit_functions() -> None:
    item = Instance("x-1", "o/r", "abc", "text", "", ["./pkg/m.py:Cls.__init__", "pkg/m.py:run"])
    gold = official_gold(item)
    assert gold.files == ["pkg/m.py"]
    assert gold.functions == ["pkg/m.py:Cls", "pkg/m.py:run"]


def test_normalize_path() -> None:
    assert normalize_path("a/src/x.py") == "src/x.py"
    assert normalize_path("./src\\y.py") == "src/y.py"
    assert normalize_path("b/./z.py") == "z.py"
