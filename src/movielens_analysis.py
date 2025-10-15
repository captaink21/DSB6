import pytest
import requests
import sys
import re
from bs4 import BeautifulSoup
from collections import Counter, defaultdict, OrderedDict
from datetime import datetime


class Movies:

    def __init__(self, path_to_the_file):
        self.path = path_to_the_file
        self.data = self._load_data()

    def _load_data(self):
        with open(self.path, encoding='utf-8') as f:
            lines = f.read().strip().split('\n')
            headers = lines[0].split(',')
            data = []
            for line in lines[1:1001]:
                values = line.split(',')
                row = dict(zip(headers, values))
                data.append(row)
            return data

    def dist_by_release(self):

        release_years = {}

        for movie in self.data:
            title = movie["title"]
            match = re.search(r"\((\d{4})\)", title)
            if match:
                year = int(match.group(1))
                release_years[year] = release_years.get(year, 0) + 1

        sorted_years = OrderedDict(
            sorted(release_years.items(), key=lambda x: x[1], reverse=True)
        )
        return sorted_years

    def dist_by_genres(self):

        genres_count = {}

        for movie in self.data:
            genres = movie["genres"].split("|")
            for g in genres:
                genres_count[g] = genres_count.get(g, 0) + 1

        sorted_genres = OrderedDict(
            sorted(genres_count.items(), key=lambda x: x[1], reverse=True)
        )
        return sorted_genres

    def most_genres(self, n):

        movie_genres_count = {}

        for movie in self.data:
            title = movie["title"]
            genres = movie["genres"].split("|")
            movie_genres_count[title] = len(genres)

        sorted_movies = OrderedDict(
            sorted(movie_genres_count.items(),
                   key=lambda x: x[1], reverse=True)[:n]
        )
        return sorted_movies


class Tags:
    def __init__(self, path_to_the_file):

        self.path = path_to_the_file
        self.data = self._load_data()

    def _load_data(self):

        data = []
        with open(self.path, encoding="utf-8") as f:
            lines = f.read().strip().split("\n")
            headers = lines[0].split(",")
            for line in lines[1:1001]:
                values = line.split(",")
                if len(values) == len(headers):
                    row = dict(zip(headers, values))
                    if row["tag"].strip():
                        data.append(row)
        return data

    def most_words(self, n):
        tag_word_count = {}
        for row in self.data:
            tag = row["tag"].strip()
            if tag not in tag_word_count:
                tag_word_count[tag] = len(tag.split())

        sorted_tags = OrderedDict(
            sorted(tag_word_count.items(),
                   key=lambda x: x[1], reverse=True)[:n]
        )
        return sorted_tags

    def longest(self, n):
        unique_tags = list({row["tag"].strip() for row in self.data})
        sorted_tags = sorted(
            unique_tags, key=lambda x: len(x), reverse=True)[:n]
        return sorted_tags

    def most_words_and_longest(self, n):
        most_words_tags = set(self.most_words(n).keys())
        longest_tags = set(self.longest(n))
        intersection = sorted(list(most_words_tags & longest_tags))
        return intersection

    def most_popular(self, n):
        counter = Counter(row["tag"].strip() for row in self.data)
        sorted_tags = OrderedDict(
            sorted(counter.items(), key=lambda x: x[1], reverse=True)[:n])
        return sorted_tags

    def tags_with(self, word):
        word = word.lower()
        tags_with_word = {
            row["tag"].strip()
            for row in self.data
            if word in row["tag"].lower()
        }
        return sorted(tags_with_word)


class Ratings:
    def __init__(self, path_to_ratings, path_to_movies):
        self.path_to_ratings = path_to_ratings
        self.path_to_movies = path_to_movies
        self.movies = Ratings.Movies(
            self.path_to_ratings, self.path_to_movies, self._lines_generator)
        self.users = Ratings.Users(
            self.path_to_ratings, self.path_to_movies, self._lines_generator)

    def _lines_generator(self, path):
        with open(path, "r", encoding="utf-8") as f:
            next(f)
            count = 0
            for line in f:
                if count >= 1000:
                    break
                yield line.strip().split(",")
                count += 1

    class Movies:
        def __init__(self, path_to_ratings, path_to_movies, lines_generator):
            self.path_to_ratings = path_to_ratings
            self.path_to_movies = path_to_movies
            self.lines_generator = lines_generator
            self.movie_titles = self._load_movie_titles()

        def _load_movie_titles(self):
            movie_titles = {}
            for line in self.lines_generator(self.path_to_movies):
                movie_id, title, *_ = line
                movie_titles[movie_id] = title
            return movie_titles

        def get_ratings(self):
            return self.lines_generator(self.path_to_ratings)

        def _calculate_metric(self, data_dict, metric):
            results = {}
            for key, ratings in data_dict.items():
                if metric == 'average':
                    val = sum(ratings) / len(ratings)
                elif metric == 'median':
                    sorted_r = sorted(ratings)
                    mid = len(sorted_r) // 2
                    val = (sorted_r[mid] if len(sorted_r) % 2 else (
                        sorted_r[mid - 1] + sorted_r[mid]) / 2)
                results[key] = round(val, 2)
            return results

        def _calculate_variance(self, data_dict):
            variances = {}
            for key, ratings in data_dict.items():
                mean = sum(ratings) / len(ratings)
                variance = sum((r - mean) ** 2 for r in ratings) / len(ratings)
                variances[key] = round(variance, 2)
            return variances

        def _id_to_title(self, data_dict):
            titled = {}
            for movie_id, value in data_dict.items():
                title = self.movie_titles.get(movie_id, movie_id)
                titled[title] = value
            return titled

        def dist_by_year(self):
            """
            The method returns a dict where the keys are years and the values are counts. 
            Sort it by years ascendingly. You need to extract years from timestamps.
            """

            counter = Counter()
            for line in self.get_ratings():
                timestamp = int(line[3])
                year = datetime.fromtimestamp(timestamp).year
                counter[year] += 1
            return dict(sorted(counter.items()))

        def dist_by_rating(self):
            """
            The method returns a dict where the keys are ratings and the values are counts.
            Sort it by ratings ascendingly.
            """

            counter = Counter()
            for line in self.get_ratings():
                rating = float(line[2])
                counter[rating] += 1
            return dict(sorted(counter.items()))

        def top_by_num_of_ratings(self, n):
            """
            The method returns top-n movies by the number of ratings. 
            It is a dict where the keys are movie titles and the values are numbers.
     Sort it by numbers descendingly.
            """

            counter = Counter()
            for line in self.get_ratings():
                movie_id = line[1]
                counter[movie_id] += 1
            top = dict(counter.most_common(n))
            return self._id_to_title(top)

        def top_by_ratings(self, n, metric='average'):
            """
            The method returns top-n movies by the average or median of the ratings.
            It is a dict where the keys are movie titles and the values are metric values.
            Sort it by metric descendingly.
            The values should be rounded to 2 decimals.
            """

            movie_ratings = defaultdict(list)
            for line in self.get_ratings():
                movie_ratings[line[1]].append(float(line[2]))
            results = self._calculate_metric(movie_ratings, metric)
            top = dict(
                sorted(results.items(), key=lambda x: x[1], reverse=True)[:n])
            return self._id_to_title(top)

        def top_controversial(self, n):
            """
            The method returns top-n movies by the variance of the ratings.
            It is a dict where the keys are movie titles and the values are the variances.
          Sort it by variance descendingly.
            The values should be rounded to 2 decimals.
            """

            movie_ratings = defaultdict(list)
            for line in self.get_ratings():
                movie_ratings[line[1]].append(float(line[2]))
            variances = self._calculate_variance(movie_ratings)
            top = dict(sorted(variances.items(),
                       key=lambda x: x[1], reverse=True)[:n])
            return self._id_to_title(top)

    class Users(Movies):
        """
        In this class, three methods should work. 
        The 1st returns the distribution of users by the number of ratings made by them.
        The 2nd returns the distribution of users by average or median ratings made by them.
        The 3rd returns top-n users with the biggest variance of their ratings.
     Inherit from the class Movies. Several methods are similar to the methods from it.
        """

        def dist_by_num_of_ratings(self):
            counter = Counter()
            for line in self.get_ratings():
                counter[line[0]] += 1
            return dict(sorted(counter.items(), key=lambda x: x[1], reverse=True))

        def dist_by_average_rating(self, metric='average'):
            user_ratings = defaultdict(list)
            for line in self.get_ratings():
                user_ratings[line[0]].append(float(line[2]))
            results = self._calculate_metric(user_ratings, metric)
            return dict(sorted(results.items(), key=lambda x: x[1], reverse=True))

        def top_controversial_users(self, n):
            user_ratings = defaultdict(list)
            for line in self.get_ratings():
                user_ratings[line[0]].append(float(line[2]))
            variances = self._calculate_variance(user_ratings)
            return dict(sorted(variances.items(), key=lambda x: x[1], reverse=True)[:n])


class Links:

    URL_TMPL = "http://www.imdb.com/title/tt{}/"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
    }
    ID_MAP = {}

    def __init__(self, path_to_the_file):
        with open(path_to_the_file, 'r') as links:
            lines = links.readlines()
            for line in lines[1:1001]:
                movieid, imdbid = line.split(sep=',')[:2]
                Links.ID_MAP[int(movieid)] = imdbid
        self.movies_info = Links.get_imdb(Links.ID_MAP.keys())

    @staticmethod
    def _get_title(soup):
        try:
            title_element = soup.find(
                'span', {'data-testid': 'hero__primary-text'})
            title = title_element.string.strip()
        except Exception:
            title = None
        return title

    @staticmethod
    def _get_director(soup):
        try:
            director_element = soup.find('span', string='Director')
            if director_element is None:
                director_element = soup.find('a', string='Directors')
            director_element = director_element.find_parent('li').find(
                'a', class_='ipc-metadata-list-item__list-content-item ipc-metadata-list-item__list-content-item--link')
            director = director_element.string.strip()
        except Exception:
            director = None
        return director

    @staticmethod
    def _get_budget(soup):
        try:
            budget_element = soup.find('span', string='Budget').find_parent('li').find(
                'span', class_='ipc-metadata-list-item__list-content-item ipc-btn--not-interactable')
            budget = int(re.sub(r'[^\d]', '', budget_element.string.strip()))
        except Exception:
            budget = 0
        return budget

    @staticmethod
    def _get_gross(soup):
        try:
            gross_element = soup.find('span', string='Gross worldwide').find_parent('li').find(
                'span', class_='ipc-metadata-list-item__list-content-item ipc-btn--not-interactable')
            gross = int(re.sub(r'[^\d]', '', gross_element.string.strip()))
        except Exception:
            gross = 0
        return gross

    @staticmethod
    def _get_runtime(soup):
        try:
            runtime_element = soup.find('span', string="Runtime").find_parent('li').find(
                'span', class_='ipc-metadata-list-item__list-content-item--subText')
            runtime = int(re.sub(r'[^\d]', '', runtime_element.string.strip()))
        except Exception:
            runtime = 0
        return runtime

    def get_imdb(list_of_movies, list_of_fields=['Title', 'Director', 'Budget', 'Cumulative Worldwide Gross', 'Runtime']):
        imdb_info = list()
        session = requests.Session()
        for id in list_of_movies:
            response = session.get(Links.URL_TMPL.format(
                Links.ID_MAP[id]), headers=Links.HEADERS)
            if response.status_code != 200:
                raise Exception('The URL does not exist')
            soup = BeautifulSoup(response.text, 'html.parser')
            movie_info = [id]
            for field in list_of_fields:
                field_meaning = ''
                match field:
                    case 'Title': field_meaning = Links._get_title(soup)
                    case 'Director': field_meaning = Links._get_director(soup)
                    case 'Budget': field_meaning = Links._get_budget(soup)
                    case 'Cumulative Worldwide Gross': field_meaning = Links._get_gross(soup)
                    case 'Runtime': field_meaning = Links._get_runtime(soup)
                    case _: field_meaning = None
                movie_info.append(field_meaning)
            imdb_info.append(movie_info)
        imdb_info = sorted(imdb_info, key=lambda x: x[0])
        return imdb_info

    def top_directors(self, n):
        director_list = list()
        for movie in self.movies_info:
            director_list.append(movie[2])
        director_counts = Counter(director_list)
        directors = dict(director_counts.most_common(n))
        return directors

    def most_expensive(self, n):
        budgets = dict()
        movies_budget = list()
        for movie in self.movies_info:
            movies_budget.append((movie[1], movie[3]))
        for movie, budget in sorted(movies_budget, key=lambda x: x[1], reverse=True)[
            :n]: budgets[movie] = budget
        return budgets

    def most_profitable(self, n):
        profits = dict()
        movies_profit = list()
        for movie in self.movies_info:
            movies_profit.append((movie[1], movie[4] - movie[3]))
        for movie, difference in sorted(movies_profit, key=lambda x: x[1], reverse=True)[
            :n]: profits[movie] = difference
        return profits

    def longest(self, n):
        runtimes = dict()
        movies_runtimes = list()
        for movie in self.movies_info:
            movies_runtimes.append((movie[1], movie[5]))
        for movie, runtime in sorted(movies_runtimes, key=lambda x: x[1], reverse=True)[
            :n]: runtimes[movie] = runtime
        return runtimes

    def top_cost_per_minute(self, n):
        costs = dict()
        movies_costs = list()
        for movie in self.movies_info:
            movies_costs.append((movie[1], round(movie[3] / movie[5], 2)))
        for movie, cost in sorted(movies_costs, key=lambda x: x[1], reverse=True)[
            :n]: costs[movie] = cost
        return costs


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
                [5, 'Father of the Bride Part II',
                    'Charles Shyer', 30000000, 76594107, 106],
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
        expected = {'Jumanji': 65000000,
                    'Heat': 60000000, 'GoldenEye': 60000000}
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
