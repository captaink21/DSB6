import pytest
from links import Links

class LinksForTests(Links):
    def __init__(self, path_to_the_file):
        with open(path_to_the_file, 'r') as links:
            lines = links.readlines()
            for line in lines[1:11]:
                movieid, imdbid = line.split(sep=',')[:2]
                Links.ID_MAP[int(movieid)] = imdbid
        self.movies_info = [[1, 'Toy Story', 'John Lasseter', 30000000, 401157969, 81],
                            [2, 'Jumanji', 'Joe Johnston', 65000000, 262821940, 104],
                            [3, 'Grumpier Old Men', 'Howard Deutch', 25000000, 71518503, 101],
                            [4, 'Waiting to Exhale', 'Forest Whitaker', 16000000, 81452156, 124],
                            [5, 'Father of the Bride Part II', 'Charles Shyer', 30000000, 76594107, 106],
                            [6, 'Heat', 'Michael Mann', 60000000, 187436818, 170],
                            [7, 'Sabrina', 'Sydney Pollack', 58000000, 53696959, 127],
                            [8, 'Tom and Huck', 'Peter Hewitt', 0, 23920048, 97],
                            [9, 'Sudden Death', 'Peter Hyams', 35000000, 64350171, 111],
                            [10, 'GoldenEye', 'Martin Campbell', 60000000, 352194034, 130]]

def test_top_directors():
    n = 2
    links = LinksForTests('links.csv')
    result = links.top_directors(n)
    assert isinstance(result, dict)
    for director, count in result.items():
        assert isinstance(director, str)
        assert isinstance(count, int)
    expected = {'John Lasseter': 1, 'Joe Johnston': 1}
    assert result == expected

def test_most_expensive():
    n = 3
    links = LinksForTests('links.csv')
    result = links.most_expensive(n)
    assert isinstance(result, dict)
    for title, budget in result.items():
        assert isinstance(title, str)
        assert isinstance(budget, int)
    expected = {'Jumanji': 65000000, 'Heat': 60000000, 'GoldenEye': 60000000}
    assert list(result.keys()) == list(expected.keys())

def test_most_profitable():
    n = 2
    links = LinksForTests('links.csv')
    result = links.most_profitable(n)
    assert isinstance(result, dict)
    for title, profit in result.items():
        assert isinstance(title, str)
        assert isinstance(profit, int)
    expected = {'Toy Story': 371157969, 'GoldenEye': 292194034}
    assert list(result.keys()) == list(expected.keys())

def test_longest():
    n = 3
    links = LinksForTests('links.csv')
    result = links.longest(n)
    assert isinstance(result, dict)
    for title, runtime in result.items():
        assert isinstance(title, str)
        assert isinstance(runtime, int)
    expected = {'Heat': 170, 'GoldenEye': 130, 'Sabrina': 127}
    assert list(result.keys()) == list(expected.keys())

def test_top_cost_per_minute():
    n = 3
    links = LinksForTests('links.csv')
    result = links.top_cost_per_minute(n)
    assert isinstance(result, dict)
    for title, cost in result.items():
        assert isinstance(title, str)
        assert isinstance(cost, (float, int)) 
    expected_keys = ['Jumanji', 'GoldenEye', 'Sabrina']
    
    assert list(result.keys()) == expected_keys
    assert result['Jumanji'] == pytest.approx(625000.0)
    assert result['GoldenEye'] == pytest.approx(461538.46)
    assert result['Sabrina'] == pytest.approx(456692.91)


def test_get_imdb():
    list_of_movies = [10, 9, 5, 6, 7, 3]
    result = Links.get_imdb(list_of_movies)
    sorted_list_of_movies = sorted(list_of_movies)
    assert isinstance(result, list)
    for i in range(len(result)): 
        assert isinstance(result[i], list)
        assert result[i][0] == sorted_list_of_movies[i]
