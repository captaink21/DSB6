import pytest
from tags import Tags
from collections import OrderedDict



def test_most_words():
    tags = Tags("tags.csv")
    result = tags.most_words(5)
    assert isinstance(result, OrderedDict)
    assert all(isinstance(k, str) for k in result.keys())
    assert all(isinstance(v, int) for v in result.values())
    values = list(result.values())
    assert values == sorted(values, reverse=True)


def test_longest():
    tags = Tags("tags.csv")
    result = tags.longest(5)
    assert isinstance(result, list)
    assert all(isinstance(tag, str) for tag in result)
    lengths = [len(tag) for tag in result]
    assert lengths == sorted(lengths, reverse=True)


def test_most_words_and_longest():
    tags = Tags("tags.csv")
    result = tags.most_words_and_longest(5)
    assert isinstance(result, list)
    assert all(isinstance(tag, str) for tag in result)
    most_words_set = set(tags.most_words(5).keys())
    longest_set = set(tags.longest(5))
    assert set(result).issubset(most_words_set & longest_set)


def test_most_popular():
    tags = Tags("tags.csv")
    result = tags.most_popular(5)
    assert isinstance(result, OrderedDict)
    assert all(isinstance(k, str) for k in result.keys())
    assert all(isinstance(v, int) for v in result.values())
    counts = list(result.values())
    assert counts == sorted(counts, reverse=True)


def test_tags_with():
    tags = Tags("tags.csv")
    result = tags.tags_with("love")
    assert isinstance(result, list)
    assert all(isinstance(tag, str) for tag in result)
    assert all("love" in tag.lower() for tag in result)
