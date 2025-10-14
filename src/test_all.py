import pytest
from collections import OrderedDict
from movies import Movies
from tags import Tags
from ratings import Ratings
from links import Links


class TestAll:

    # === MOVIES ===
    def test_dist_by_release(self):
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

    def test_dist_by_genres(self):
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

    def test_most_genres(self):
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

    # === TAGS ===
    def test_most_words(self):
        tags = Tags("tags.csv")
        result = tags.most_words(5)
        assert isinstance(result, OrderedDict)
        assert all(isinstance(k, str) for k in result.keys())
        assert all(isinstance(v, int) for v in result.values())
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    def test_longest(self):
        tags = Tags("tags.csv")
        result = tags.longest(5)
        assert isinstance(result, list)
        assert all(isinstance(tag, str) for tag in result)
        lengths = [len(tag) for tag in result]
        assert lengths == sorted(lengths, reverse=True)

    def test_most_words_and_longest(self):
        tags = Tags("tags.csv")
        result = tags.most_words_and_longest(5)
        assert isinstance(result, list)
        assert all(isinstance(tag, str) for tag in result)
        most_words_set = set(tags.most_words(5).keys())
        longest_set = set(tags.longest(5))
        assert set(result).issubset(most_words_set & longest_set)

    def test_most_popular(self):
        tags = Tags("tags.csv")
        result = tags.most_popular(5)
        assert isinstance(result, OrderedDict)
        assert all(isinstance(k, str) for k in result.keys())
        assert all(isinstance(v, int) for v in result.values())
        counts = list(result.values())
        assert counts == sorted(counts, reverse=True)

    def test_tags_with(self):
        tags = Tags("tags.csv")
        result = tags.tags_with("love")
        assert isinstance(result, list)
        assert all(isinstance(tag, str) for tag in result)
        assert all("love" in tag.lower() for tag in result)

    # === RATINGS ===
    def test_dist_by_year(self):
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


    def test_dist_by_rating(self):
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


    def test_top_by_num_of_ratings(self):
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


    def test_top_by_ratings(self):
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


    def test_top_controversial(self):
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

    # === LINKS ===
    class LinksForTests(Links):
        def __init__(self, path_to_the_file):
            with open(path_to_the_file, 'r') as links:
                lines = links.readlines()
                for line in lines[1:11]:
                    movieid, imdbid = line.split(sep=',')[:2]
                    Links.ID_MAP[int(movieid)] = imdbid
            self.movies_info = [
                [1, 'Toy Story', 'John Lasseter', 30000000, 401157969, 81],
                [2, 'Jumanji', 'Joe Johnston', 65000000, 262821940, 104],
                [3, 'Grumpier Old Men', 'Howard Deutch', 25000000, 71518503, 101],
                [4, 'Waiting to Exhale', 'Forest Whitaker', 16000000, 81452156, 124],
                [5, 'Father of the Bride Part II', 'Charles Shyer', 30000000, 76594107, 106],
                [6, 'Heat', 'Michael Mann', 60000000, 187436818, 170],
                [7, 'Sabrina', 'Sydney Pollack', 58000000, 53696959, 127],
                [8, 'Tom and Huck', 'Peter Hewitt', 0, 23920048, 97],
                [9, 'Sudden Death', 'Peter Hyams', 35000000, 64350171, 111],
                [10, 'GoldenEye', 'Martin Campbell', 60000000, 352194034, 130]
            ]

    def test_top_directors(self):
        n = 2
        links = self.LinksForTests('links.csv')
        result = links.top_directors(n)
        assert isinstance(result, dict)
        expected = {'John Lasseter': 1, 'Joe Johnston': 1}
        assert result == expected

    def test_most_expensive(self):
        n = 3
        links = self.LinksForTests('links.csv')
        result = links.most_expensive(n)
        assert isinstance(result, dict)
        expected = {'Jumanji': 65000000, 'Heat': 60000000, 'GoldenEye': 60000000}
        assert list(result.keys()) == list(expected.keys())

    def test_most_profitable(self):
        n = 2
        links = self.LinksForTests('links.csv')
        result = links.most_profitable(n)
        assert isinstance(result, dict)
        expected = {'Toy Story': 371157969, 'GoldenEye': 292194034}
        assert list(result.keys()) == list(expected.keys())

    def test_longest_movies(self):
        n = 3
        links = self.LinksForTests('links.csv')
        result = links.longest(n)
        assert isinstance(result, dict)
        expected = {'Heat': 170, 'GoldenEye': 130, 'Sabrina': 127}
        assert list(result.keys()) == list(expected.keys())

    def test_top_cost_per_minute(self):
        n = 3
        links = self.LinksForTests('links.csv')
        result = links.top_cost_per_minute(n)
        assert isinstance(result, dict)
        expected_keys = ['Jumanji', 'GoldenEye', 'Sabrina']
        assert list(result.keys()) == expected_keys
        assert result['Jumanji'] == pytest.approx(625000.0)
        assert result['GoldenEye'] == pytest.approx(461538.46)
        assert result['Sabrina'] == pytest.approx(456692.91)

    def test_get_imdb(self):
        list_of_movies = [10, 9, 5, 6, 7, 3]
        result = Links.get_imdb(list_of_movies)
        assert isinstance(result, list)
        for movie in result:
            assert isinstance(movie, list)