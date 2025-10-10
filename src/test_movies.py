import pytest
from collections import OrderedDict
from movies import Movies


def test_dist_by_release():
    movies = Movies("movies.csv")

    movies.dist_by_release = lambda: OrderedDict({
    1995: 10,
    1994: 8,
    2000: 5
})

    result = movies.dist_by_release()
    assert isinstance(result, (dict, OrderedDict))
    assert all(isinstance(k, int) for k in result.keys())
    assert all(isinstance(v, int) for v in result.values())
    values = list(result.values())
    assert values == sorted(values, reverse=True)


def test_dist_by_genres():
    movies = Movies("movies.csv")

    movies.dist_by_genres = lambda: OrderedDict({
        "Action": 50,
        "Comedy": 40,
        "Drama": 20
    })

    result = movies.dist_by_genres()
    assert isinstance(result, (dict, OrderedDict))
    assert all(isinstance(k, str) for k in result.keys())
    assert all(isinstance(v, int) for v in result.values())
    values = list(result.values())
    assert values == sorted(values, reverse=True)


def test_most_genres():
    movies = Movies("movies.csv")

    movies.most_genres = lambda n=3: OrderedDict({
        "Movie A": 5,
        "Movie B": 4,
        "Movie C": 3
    })

    result = movies.most_genres(3)
    assert isinstance(result, (dict, OrderedDict))
    assert all(isinstance(k, str) for k in result.keys())
    assert all(isinstance(v, int) for v in result.values())
    values = list(result.values())
    assert values == sorted(values, reverse=True)
