from trie import Trie


class Homework(Trie):
    def count_words_with_suffix(self, pattern) -> int:
        if not isinstance(pattern, str):
            raise TypeError("pattern must be a string")
        if not pattern:
            return self.size

        count = 0

        def dfs(node, path: list[str]) -> None:
            nonlocal count
            if node.value is not None and len(path) >= len(pattern):
                if path[-len(pattern) :] == list(pattern):
                    count += 1
            for char, child in node.children.items():
                path.append(char)
                dfs(child, path)
                path.pop()

        dfs(self.root, [])
        return count

    def has_prefix(self, prefix) -> bool:
        if not isinstance(prefix, str):
            raise TypeError("prefix must be a string")
        if prefix == "":
            return self.size > 0

        current = self.root
        for char in prefix:
            if char not in current.children:
                return False
            current = current.children[char]
        return True


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    assert trie.count_words_with_suffix("e") == 1
    assert trie.count_words_with_suffix("ion") == 1
    assert trie.count_words_with_suffix("a") == 1
    assert trie.count_words_with_suffix("at") == 1

    assert trie.has_prefix("app") is True
    assert trie.has_prefix("bat") is False
    assert trie.has_prefix("ban") is True
    assert trie.has_prefix("ca") is True

    assert trie.count_words_with_suffix("") == 4
    assert trie.has_prefix("") is True

    try:
        trie.count_words_with_suffix(123)
        raise AssertionError("Expected TypeError for non-string pattern")
    except TypeError:
        pass

    try:
        trie.has_prefix(None)
        raise AssertionError("Expected TypeError for non-string prefix")
    except TypeError:
        pass

    print("All tests passed.")
