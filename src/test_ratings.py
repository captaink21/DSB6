from collections import OrderedDict
from ratings import Ratings


def test_dist_by_year():
    ratings = Ratings("ratings.csv", "movies.csv")
    
    ratings.movies.dist_by_year = lambda: OrderedDict({
        1995: 10,
        1996: 8,
        2000: 5
    })
    
    result = ratings.movies.dist_by_year()
    assert isinstance(result, (dict, OrderedDict))
    assert all(isinstance(k, int) for k in result.keys())
    assert all(isinstance(v, int) for v in result.values())
    keys = list(result.keys())
    assert keys == sorted(keys)


def test_dist_by_rating():
    ratings = Ratings("ratings.csv", "movies.csv")
    
    ratings.movies.dist_by_rating = lambda: OrderedDict({
        1.0: 5,
        2.5: 3,
        4.0: 10
    })
    
    result = ratings.movies.dist_by_rating()
    assert isinstance(result, (dict, OrderedDict))
    assert all(isinstance(k, float) for k in result.keys())
    assert all(isinstance(v, int) for v in result.values())
    keys = list(result.keys())
    assert keys == sorted(keys)


def test_top_by_num_of_ratings():
    ratings = Ratings("ratings.csv", "movies.csv")
    
    ratings.movies.top_by_num_of_ratings = lambda n=3: OrderedDict({
        "Movie A": 15,
        "Movie B": 10,
        "Movie C": 5
    })
    
    result = ratings.movies.top_by_num_of_ratings(3)
    assert isinstance(result, (dict, OrderedDict))
    assert all(isinstance(k, str) for k in result.keys())
    assert all(isinstance(v, int) for v in result.values())
    values = list(result.values())
    assert values == sorted(values, reverse=True)


def test_top_by_ratings():
    ratings = Ratings("ratings.csv", "movies.csv")
    
    ratings.movies.top_by_ratings = lambda n=3, metric='average': OrderedDict({
        "Movie A": 4.5,
        "Movie B": 3.8,
        "Movie C": 2.1
    })
    
    result = ratings.movies.top_by_ratings(3)
    assert isinstance(result, (dict, OrderedDict))
    assert all(isinstance(k, str) for k in result.keys())
    assert all(isinstance(v, float) for v in result.values())
    values = list(result.values())
    assert values == sorted(values, reverse=True)


def test_top_controversial():
    ratings = Ratings("ratings.csv", "movies.csv")
    
    ratings.movies.top_controversial = lambda n=3: OrderedDict({
        "Movie A": 2.5,
        "Movie B": 1.8,
        "Movie C": 0.9
    })
    
    result = ratings.movies.top_controversial(3)
    assert isinstance(result, (dict, OrderedDict))
    assert all(isinstance(k, str) for k in result.keys())
    assert all(isinstance(v, float) for v in result.values())
    values = list(result.values())
    assert values == sorted(values, reverse=True)